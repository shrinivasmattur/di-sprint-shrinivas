"""Shared test helpers and fixture builders for Annapoorna Tiffin Centre tests."""

from datetime import datetime
from zoneinfo import ZoneInfo

from accounts.models import User
from operations.models import Kitchen, Office

IST = ZoneInfo("Asia/Kolkata")


def ist_datetime(year: int, month: int, day: int, hour: int, minute: int, second: int = 0) -> datetime:
    """Build a timezone-aware datetime in Asia/Kolkata."""
    return datetime(year, month, day, hour, minute, second, tzinfo=IST)


def create_sample_setup():
    """Create the two kitchens, four sample offices, and role-based user accounts."""
    k1 = Kitchen.objects.create(
        code="K1",
        name="Mysuru Central Kitchen",
        location="Saraswathipuram",
        daily_capacity=160,
    )
    k2 = Kitchen.objects.create(
        code="K2",
        name="Hebbal Hub Kitchen",
        location="Hebbal Industrial Area",
        daily_capacity=120,
    )

    hebbal = Office.objects.create(
        code="HEB",
        name="Hebbal Software Office",
        address_area="Hebbal",
        assigned_kitchen=k2,
    )
    saraswathipuram = Office.objects.create(
        code="SAR",
        name="Saraswathipuram Bank Branch",
        address_area="Saraswathipuram",
        assigned_kitchen=k1,
    )
    law_college = Office.objects.create(
        code="LAW",
        name="Law College Office",
        address_area="JLB Road",
        assigned_kitchen=k1,
    )
    hospital = Office.objects.create(
        code="HOS",
        name="Hospital Admin",
        address_area="Irwin Road",
        assigned_kitchen=k1,
    )

    owner = User.objects.create_user(username="owner_test", password="TestPassword!123", role=User.Role.OWNER)
    kitchen1_user = User.objects.create_user(
        username="k1_test", password="TestPassword!123", role=User.Role.KITCHEN, kitchen=k1
    )
    kitchen2_user = User.objects.create_user(
        username="k2_test", password="TestPassword!123", role=User.Role.KITCHEN, kitchen=k2
    )
    hebbal_user = User.objects.create_user(
        username="heb_test", password="TestPassword!123", role=User.Role.OFFICE, office=hebbal
    )
    sar_user = User.objects.create_user(
        username="sar_test", password="TestPassword!123", role=User.Role.OFFICE, office=saraswathipuram
    )
    law_user = User.objects.create_user(
        username="law_test", password="TestPassword!123", role=User.Role.OFFICE, office=law_college
    )
    hos_user = User.objects.create_user(
        username="hos_test", password="TestPassword!123", role=User.Role.OFFICE, office=hospital
    )

    return {
        "k1": k1,
        "k2": k2,
        "offices": {
            "hebbal": hebbal,
            "saraswathipuram": saraswathipuram,
            "law_college": law_college,
            "hospital": hospital,
        },
        "users": {
            "owner": owner,
            "kitchen1": kitchen1_user,
            "kitchen2": kitchen2_user,
            "hebbal": hebbal_user,
            "saraswathipuram": sar_user,
            "law_college": law_user,
            "hospital": hos_user,
        },
    }
