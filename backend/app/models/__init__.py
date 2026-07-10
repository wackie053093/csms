"""Database models package"""
from . import (
    building,
    conflict,
    course,
    instructor,
    program,
    room,
    schedule,
    section,
    semester,
    time_slot,
    user,
)

__all__ = [
    "user",
    "instructor",
    "program",
    "course",
    "section",
    "room",
    "building",
    "time_slot",
    "semester",
    "schedule",
    "conflict",
]
