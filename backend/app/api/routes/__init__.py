"""API routes"""
from . import (
    auth,
    buildings,
    conflicts,
    courses,
    instructors,
    programs,
    reports,
    rooms,
    schedules,
    sections,
    semesters,
    settings,
    time_slots,
    users,
)

__all__ = [
    "auth",
    "users",
    "instructors",
    "programs",
    "courses",
    "sections",
    "rooms",
    "buildings",
    "time_slots",
    "semesters",
    "schedules",
    "conflicts",
    "reports",
    "settings",
]
