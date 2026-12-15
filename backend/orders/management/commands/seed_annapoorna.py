"""Management command to seed Annapoorna Tiffin Centre demo kitchens, offices, users, and sample orders."""

import os
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from operations.models import Kitchen, Office
from orders.models import Order, OrderItem

IST = ZoneInfo("Asia/Kolkata")


class Command(BaseCommand):
    help = "Seed Kitchen 1 & 2, sample Mysuru offices, role accounts, and sample orders."

    def add_arguments(self, parser):
        parser.add_argument(
            "--password",
            type=str,
            default=os.environ.get("SEED_DEMO_PASSWORD", ""),
            help="Password for seeded demo accounts (or set SEED_DEMO_PASSWORD env var).",
        )
        parser.add_argument(
            "--with-history",
            action="store_true",
            help="Also seed 6 previous days of sample historical orders for analytics charts.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        password = options["password"].strip()
        if not password:
            raise CommandError(
                "Provide --password <value> or set SEED_DEMO_PASSWORD in the environment."
            )

        # 1. Kitchens
        k1, _ = Kitchen.objects.update_or_create(
            code="K1",
            defaults={
                "name": "Mysuru Central Kitchen",
                "location": "Saraswathipuram & Central Mysuru",
                "daily_capacity": 160,
                "is_active": True,
            },
        )
        k2, _ = Kitchen.objects.update_or_create(
            code="K2",
            defaults={
                "name": "Hebbal Hub Kitchen",
                "location": "Hebbal Industrial Area, Mysuru",
                "daily_capacity": 120,
                "is_active": True,
            },
        )

        # 2. Offices & Sample Kitchen Assignments
        office_specs = [
            {
                "code": "HEB",
                "name": "Hebbal Software Office",
                "address_area": "Hebbal Industrial Estate, Mysuru",
                "contact_person": "Raghavendra Rao",
                "contact_phone": "+91-98450-11001",
                "assigned_kitchen": k2,
                "username": "hebbal_office",
            },
            {
                "code": "SAR",
                "name": "Saraswathipuram Bank Branch",
                "address_area": "1st Main, Saraswathipuram, Mysuru",
                "contact_person": "Meenakshi Iyer",
                "contact_phone": "+91-98450-11002",
                "assigned_kitchen": k1,
                "username": "saraswathipuram_office",
            },
            {
                "code": "LAW",
                "name": "Law College Office",
                "address_area": "JLB Road, Mysuru",
                "contact_person": "Prakash Shetty",
                "contact_phone": "+91-98450-11003",
                "assigned_kitchen": k1,
                "username": "law_college_office",
            },
            {
                "code": "HOS",
                "name": "Hospital Admin",
                "address_area": "Irwin Road, Mysuru",
                "contact_person": "Dr. Kavitha Nair",
                "contact_phone": "+91-98450-11004",
                "assigned_kitchen": k1,
                "username": "hospital_office",
            },
        ]

        offices_by_code: dict[str, Office] = {}
        users_by_code: dict[str, User] = {}

        for spec in office_specs:
            office, _ = Office.objects.update_or_create(
                code=spec["code"],
                defaults={
                    "name": spec["name"],
                    "address_area": spec["address_area"],
                    "contact_person": spec["contact_person"],
                    "contact_phone": spec["contact_phone"],
                    "assigned_kitchen": spec["assigned_kitchen"],
                    "is_active": True,
                },
            )
            offices_by_code[spec["code"]] = office

            user, _ = User.objects.get_or_create(
                username=spec["username"],
                defaults={
                    "role": User.Role.OFFICE,
                    "office": office,
                    "email": f"{spec['username']}@annapoorna.example",
                },
            )
            user.role = User.Role.OFFICE
            user.office = office
            user.kitchen = None
            user.set_password(password)
            user.save()
            users_by_code[spec["code"]] = user

        # 3. Owner and Kitchen Staff Users
        owner, _ = User.objects.get_or_create(
            username="owner",
            defaults={
                "role": User.Role.OWNER,
                "email": "owner@annapoorna.example",
                "first_name": "Annapoorna",
                "last_name": "Owner",
            },
        )
        owner.role = User.Role.OWNER
        owner.office = None
        owner.kitchen = None
        owner.set_password(password)
        owner.save()

        for username, kitchen in [("kitchen1", k1), ("kitchen2", k2)]:
            staff, _ = User.objects.get_or_create(
                username=username,
                defaults={
                    "role": User.Role.KITCHEN,
                    "kitchen": kitchen,
                    "email": f"{username}@annapoorna.example",
                },
            )
            staff.role = User.Role.KITCHEN
            staff.kitchen = kitchen
            staff.office = None
            staff.set_password(password)
            staff.save()

        # 4. Sample Orders for Today (IST)
        today_ist = timezone.now().astimezone(IST).date()

        sample_orders = [
            {
                "code": "HOS",
                "veg": 30,
                "non_veg": 0,
                "jain": 5,
                "submitted_time": time(8, 40, 0),
                "status": Order.Status.ACCEPTED,
                "reason": "",
            },
            {
                "code": "HEB",
                "veg": 40,
                "non_veg": 20,
                "jain": 4,
                "submitted_time": time(9, 12, 0),
                "status": Order.Status.ACCEPTED,
                "reason": "",
            },
            {
                "code": "SAR",
                "veg": 15,
                "non_veg": 0,
                "jain": 0,
                "submitted_time": time(9, 58, 0),
                "status": Order.Status.ACCEPTED,
                "reason": "",
            },
            {
                "code": "LAW",
                "veg": 0,
                "non_veg": 10,
                "jain": 0,
                "submitted_time": time(10, 4, 0),
                "status": Order.Status.REJECTED,
                "reason": (
                    "Order rejected: same-day orders must be submitted before 10:00 AM IST "
                    "(received at 10:04:00 AM IST)."
                ),
            },
        ]

        if not Order.objects.filter(delivery_date=today_ist).exists():
            for entry in sample_orders:
                office = offices_by_code[entry["code"]]
                submitted_ist = datetime.combine(today_ist, entry["submitted_time"], tzinfo=IST)
                order = Order.objects.create(
                    office=office,
                    kitchen=office.assigned_kitchen,
                    submitted_by=users_by_code[entry["code"]],
                    delivery_date=today_ist,
                    status=entry["status"],
                    rejection_reason=entry["reason"],
                    submitted_at=submitted_ist,
                )
                OrderItem.objects.bulk_create(
                    [
                        OrderItem(order=order, meal_type=OrderItem.MealType.VEG, quantity=entry["veg"]),
                        OrderItem(
                            order=order,
                            meal_type=OrderItem.MealType.NON_VEG,
                            quantity=entry["non_veg"],
                        ),
                        OrderItem(
                            order=order,
                            meal_type=OrderItem.MealType.JAIN,
                            quantity=entry["jain"],
                        ),
                    ]
                )

        if options["with_history"]:
            for days_ago in range(1, 7):
                past_date = today_ist - timedelta(days=days_ago)
                if Order.objects.filter(delivery_date=past_date).exists():
                    continue
                for idx, entry in enumerate(sample_orders):
                    office = offices_by_code[entry["code"]]
                    submitted_ist = datetime.combine(
                        past_date,
                        time(9, 5 + idx * 10, 0) if idx < 3 else time(10, 2, 0),
                        tzinfo=IST,
                    )
                    is_late = idx == 3 and days_ago % 2 == 0
                    order = Order.objects.create(
                        office=office,
                        kitchen=office.assigned_kitchen,
                        submitted_by=users_by_code[entry["code"]],
                        delivery_date=past_date,
                        status=Order.Status.REJECTED if is_late else Order.Status.ACCEPTED,
                        rejection_reason=(
                            "Order rejected: same-day orders must be submitted before 10:00 AM IST."
                            if is_late
                            else ""
                        ),
                        submitted_at=submitted_ist,
                    )
                    OrderItem.objects.bulk_create(
                        [
                            OrderItem(
                                order=order,
                                meal_type=OrderItem.MealType.VEG,
                                quantity=entry["veg"] + (days_ago % 3) * 2,
                            ),
                            OrderItem(
                                order=order,
                                meal_type=OrderItem.MealType.NON_VEG,
                                quantity=entry["non_veg"] + (days_ago % 2) * 3,
                            ),
                            OrderItem(
                                order=order,
                                meal_type=OrderItem.MealType.JAIN,
                                quantity=entry["jain"] + (days_ago % 2),
                            ),
                        ]
                    )

        self.stdout.write(self.style.SUCCESS("Seeded Annapoorna Tiffin Centre data successfully."))
