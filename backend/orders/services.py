"""Business logic for 10:00 AM IST cutoff enforcement, kitchen counts, and analytics."""

from datetime import date, datetime, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from django.db import transaction
from django.db.models import Case, IntegerField, Sum, When
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from operations.models import Kitchen, Office
from .models import Order, OrderItem

IST = ZoneInfo("Asia/Kolkata")
CUTOFF_TIME = time(10, 0, 0)


def get_ist_now() -> datetime:
    """Return the authoritative server timestamp converted to Asia/Kolkata."""
    return timezone.now().astimezone(IST)


def get_cutoff_status() -> dict:
    """Return current server IST time and whether same-day ordering is still open."""
    now_ist = get_ist_now()
    cutoff_dt = datetime.combine(now_ist.date(), CUTOFF_TIME, tzinfo=IST)
    is_open = now_ist.time() < CUTOFF_TIME
    seconds_remaining = max(0, int((cutoff_dt - now_ist).total_seconds())) if is_open else 0

    return {
        "timezone": "Asia/Kolkata",
        "server_time_ist": now_ist.isoformat(),
        "today_ist": now_ist.date().isoformat(),
        "cutoff_time": CUTOFF_TIME.strftime("%H:%M:%S"),
        "is_same_day_open": is_open,
        "seconds_until_cutoff": seconds_remaining,
    }


def submit_office_order(
    *,
    user,
    delivery_date: date,
    veg_quantity: int,
    non_veg_quantity: int,
    jain_quantity: int = 0,
) -> tuple[Order, bool]:
    """
    Validate and record an office lunch order using server-side IST time.

    Rules:
    - Past delivery dates (< today in Asia/Kolkata) are rejected with ValidationError.
    - Same-day orders (delivery_date == today IST) submitted at or after 10:00:00 AM IST
      are persisted with status=REJECTED for audit/owner visibility and return (order, False).
    - Same-day orders before 10:00:00 AM IST and future-date orders are ACCEPTED.
    """
    office_id = getattr(user, "office_id", None)
    office = (
        Office.objects.select_related("assigned_kitchen").filter(pk=office_id).first()
        if office_id
        else None
    )
    if office is None or not office.is_active:
        raise ValidationError({"office": "Your office account is missing or inactive."})

    kitchen = office.assigned_kitchen
    if kitchen is None or not kitchen.is_active:
        raise ValidationError({"kitchen": "Assigned preparation kitchen is inactive."})

    # Always read the authoritative server clock; never trust client timestamps.
    now_utc = timezone.now()
    now_ist = now_utc.astimezone(IST)
    today_ist = now_ist.date()

    if delivery_date < today_ist:
        raise ValidationError(
            {"delivery_date": "Delivery date cannot be in the past (Asia/Kolkata)."}
        )

    is_same_day = delivery_date == today_ist
    is_late = is_same_day and (now_ist.time() >= CUTOFF_TIME)

    status = Order.Status.REJECTED if is_late else Order.Status.ACCEPTED
    rejection_reason = (
        f"Order rejected: same-day orders must be submitted before 10:00 AM IST "
        f"(received at {now_ist.strftime('%I:%M:%S %p')} IST)."
        if is_late
        else ""
    )

    with transaction.atomic():
        order = Order.objects.create(
            office=office,
            kitchen=kitchen,
            submitted_by=user,
            delivery_date=delivery_date,
            status=status,
            rejection_reason=rejection_reason,
            submitted_at=now_utc,
        )
        OrderItem.objects.bulk_create(
            [
                OrderItem(
                    order=order,
                    meal_type=OrderItem.MealType.VEG,
                    quantity=veg_quantity,
                ),
                OrderItem(
                    order=order,
                    meal_type=OrderItem.MealType.NON_VEG,
                    quantity=non_veg_quantity,
                ),
                OrderItem(
                    order=order,
                    meal_type=OrderItem.MealType.JAIN,
                    quantity=jain_quantity,
                ),
            ]
        )

    # Re-fetch items so property accessors are populated without extra queries.
    order = (
        Order.objects.select_related("office", "kitchen", "submitted_by")
        .prefetch_related("items")
        .get(pk=order.pk)
    )
    return order, not is_late


def _aggregate_order_items(queryset) -> dict:
    """Compute veg, non-veg, and total box sums for a queryset of Orders."""
    order_ids = queryset.values_list("id", flat=True)
    agg = OrderItem.objects.filter(order_id__in=order_ids).aggregate(
        total_veg=Sum(
            Case(
                When(meal_type=OrderItem.MealType.VEG, then="quantity"),
                default=0,
                output_field=IntegerField(),
            )
        ),
        total_non_veg=Sum(
            Case(
                When(meal_type=OrderItem.MealType.NON_VEG, then="quantity"),
                default=0,
                output_field=IntegerField(),
            )
        ),
        total_jain=Sum(
            Case(
                When(meal_type=OrderItem.MealType.JAIN, then="quantity"),
                default=0,
                output_field=IntegerField(),
            )
        ),
    )
    total_veg = agg["total_veg"] or 0
    total_non_veg = agg["total_non_veg"] or 0
    total_jain = agg["total_jain"] or 0
    return {
        "total_veg": total_veg,
        "total_non_veg": total_non_veg,
        "total_jain": total_jain,
        "total_boxes": total_veg + total_non_veg + total_jain,
    }


def get_kitchen_dashboard_data(kitchen: Kitchen, target_date: date) -> dict:
    """Build real-time preparation counts and office-wise breakdown for one kitchen."""
    accepted_orders = (
        Order.objects.filter(
            kitchen=kitchen,
            delivery_date=target_date,
            status=Order.Status.ACCEPTED,
        )
        .select_related("office", "submitted_by")
        .prefetch_related("items")
        .order_by("submitted_at")
    )

    rejected_count = Order.objects.filter(
        kitchen=kitchen,
        delivery_date=target_date,
        status=Order.Status.REJECTED,
    ).count()

    office_orders = []
    total_veg = 0
    total_non_veg = 0
    total_jain = 0

    for order in accepted_orders:
        veg = order.veg_quantity
        non_veg = order.non_veg_quantity
        jain = order.jain_quantity
        total = veg + non_veg + jain
        total_veg += veg
        total_non_veg += non_veg
        total_jain += jain

        office_orders.append(
            {
                "order_id": order.id,
                "office_id": order.office_id,
                "office_name": order.office.name,
                "office_code": order.office.code,
                "address_area": order.office.address_area,
                "veg_quantity": veg,
                "non_veg_quantity": non_veg,
                "jain_quantity": jain,
                "total_boxes": total,
                "submitted_at_ist": order.submitted_at.astimezone(IST).isoformat(),
                "status": order.status,
            }
        )

    total_boxes = total_veg + total_non_veg + total_jain
    capacity_pct = (
        round((total_boxes / kitchen.daily_capacity) * 100, 1)
        if kitchen.daily_capacity > 0
        else 0.0
    )
    estimated_order_value = None
    if kitchen.veg_price_per_box is not None and kitchen.non_veg_price_per_box is not None:
        estimated_order_value = str(
            (
                Decimal(total_veg) * kitchen.veg_price_per_box
                + Decimal(total_jain) * kitchen.veg_price_per_box
                + Decimal(total_non_veg) * kitchen.non_veg_price_per_box
            ).quantize(Decimal("0.01"))
        )

    return {
        "date": target_date.isoformat(),
        "kitchen": {
            "id": kitchen.id,
            "name": kitchen.name,
            "code": kitchen.code,
            "location": kitchen.location,
            "daily_capacity": kitchen.daily_capacity,
            "estimated_order_value": estimated_order_value,
        },
        "summary": {
            "total_veg": total_veg,
            "total_non_veg": total_non_veg,
            "total_jain": total_jain,
            "total_boxes": total_boxes,
            "accepted_orders_count": len(office_orders),
            "rejected_orders_count": rejected_count,
            "capacity_utilization_pct": capacity_pct,
        },
        "consolidated_preparation": [
            {"meal_type": "VEG", "label": "Vegetarian Lunch Boxes", "quantity": total_veg},
            {"meal_type": "NON_VEG", "label": "Non-Vegetarian Lunch Boxes", "quantity": total_non_veg},
            {"meal_type": "JAIN", "label": "Jain Lunch Boxes", "quantity": total_jain},
        ],
        "office_orders": office_orders,
    }


def get_owner_kitchen_totals(target_date: date) -> list[dict]:
    """Return daily accepted totals and rejection counts for every active kitchen."""
    kitchens = Kitchen.objects.filter(is_active=True).order_by("code")
    results = []
    for kitchen in kitchens:
        accepted_qs = Order.objects.filter(
            kitchen=kitchen,
            delivery_date=target_date,
            status=Order.Status.ACCEPTED,
        )
        totals = _aggregate_order_items(accepted_qs)
        rejected_count = Order.objects.filter(
            kitchen=kitchen,
            delivery_date=target_date,
            status=Order.Status.REJECTED,
        ).count()
        results.append(
            {
                "kitchen_id": kitchen.id,
                "kitchen_name": kitchen.name,
                "kitchen_code": kitchen.code,
                "location": kitchen.location,
                "daily_capacity": kitchen.daily_capacity,
                "assigned_offices_count": kitchen.offices.filter(is_active=True).count(),
                "accepted_orders_count": accepted_qs.count(),
                "rejected_orders_count": rejected_count,
                **totals,
            }
        )
    return results


def get_owner_analytics(days: int = 14) -> dict:
    """Build multi-day trend series and operational KPIs for Owner Recharts dashboards."""
    days = max(1, min(days, 90))
    today_ist = get_ist_now().date()
    start_date = today_ist - timedelta(days=days - 1)

    orders = (
        Order.objects.filter(delivery_date__gte=start_date, delivery_date__lte=today_ist)
        .select_related("kitchen", "office")
        .prefetch_related("items")
    )

    daily_map: dict[date, dict] = {}
    for offset in range(days):
        d = start_date + timedelta(days=offset)
        daily_map[d] = {
            "date": d.isoformat(),
            "veg": 0,
            "non_veg": 0,
            "jain": 0,
            "total_boxes": 0,
            "accepted_orders": 0,
            "rejected_orders": 0,
        }

    total_accepted_veg = 0
    total_accepted_non_veg = 0
    total_accepted_jain = 0
    total_accepted_orders = 0
    total_rejected_orders = 0

    for order in orders:
        bucket = daily_map.get(order.delivery_date)
        if bucket is None:
            continue
        if order.status == Order.Status.ACCEPTED:
            veg = order.veg_quantity
            non_veg = order.non_veg_quantity
            jain = order.jain_quantity
            bucket["veg"] += veg
            bucket["non_veg"] += non_veg
            bucket["jain"] += jain
            bucket["total_boxes"] += veg + non_veg + jain
            bucket["accepted_orders"] += 1
            total_accepted_veg += veg
            total_accepted_non_veg += non_veg
            total_accepted_jain += jain
            total_accepted_orders += 1
        else:
            bucket["rejected_orders"] += 1
            total_rejected_orders += 1

    return {
        "range_days": days,
        "start_date": start_date.isoformat(),
        "end_date": today_ist.isoformat(),
        "summary": {
            "total_accepted_orders": total_accepted_orders,
            "total_rejected_orders": total_rejected_orders,
            "total_veg_boxes": total_accepted_veg,
            "total_non_veg_boxes": total_accepted_non_veg,
            "total_jain_boxes": total_accepted_jain,
            "total_lunch_boxes": total_accepted_veg + total_accepted_non_veg + total_accepted_jain,
        },
        "daily_trends": list(daily_map.values()),
        "today_kitchen_totals": get_owner_kitchen_totals(today_ist),
    }
