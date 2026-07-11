"""Advanced scheduling engine with conflict detection and optimization."""

import asyncio
from datetime import datetime, time, timedelta
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import logging

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

logger = logging.getLogger(__name__)


class ConflictType(Enum):
    """Types of scheduling conflicts."""
    INSTRUCTOR_OVERLAP = "instructor_overlap"
    ROOM_OVERLAP = "room_overlap"
    SECTION_OVERLAP = "section_overlap"
    INSTRUCTOR_OVERLOAD = "instructor_overload"
    ROOM_CAPACITY = "room_capacity"
    OTHER = "other"


@dataclass
class TimeSlot:
    """Represents a time slot for scheduling."""
    day_of_week: int  # 0-6 (Monday-Sunday)
    start_time: time
    end_time: time

    def overlaps_with(self, other: "TimeSlot") -> bool:
        """Check if this slot overlaps with another."""
        if self.day_of_week != other.day_of_week:
            return False
        return self.start_time < other.end_time and other.start_time < self.end_time

    def duration_minutes(self) -> int:
        """Get duration in minutes."""
        start_mins = self.start_time.hour * 60 + self.start_time.minute
        end_mins = self.end_time.hour * 60 + self.end_time.minute
        return end_mins - start_mins


@dataclass
class Conflict:
    """Represents a scheduling conflict."""
    conflict_type: ConflictType
    schedule_ids: List[int]
    description: str
    resolution_suggestion: Optional[str] = None
    severity: int = 1  # 1-5, where 5 is critical


class SchedulingEngine:
    """Advanced scheduling engine for class scheduling."""

    def __init__(self, db: AsyncSession):
        """Initialize scheduling engine."""
        self.db = db
        self.conflicts: List[Conflict] = []

    async def detect_conflicts(self, schedule_id: int) -> List[Conflict]:
        """Detect all conflicts for a given schedule."""
        from app.models.schedule import Schedule
        from app.models.instructor import Instructor
        from app.models.room import Room

        # Get the schedule
        stmt = select(Schedule).where(Schedule.id == schedule_id)
        result = await self.db.execute(stmt)
        schedule = result.scalar_one_or_none()

        if not schedule:
            return []

        conflicts = []

        # Check instructor overlap
        instructor_conflicts = await self._check_instructor_overlap(schedule)
        conflicts.extend(instructor_conflicts)

        # Check room overlap
        room_conflicts = await self._check_room_overlap(schedule)
        conflicts.extend(room_conflicts)

        # Check section overlap
        section_conflicts = await self._check_section_overlap(schedule)
        conflicts.extend(section_conflicts)

        # Check instructor overload
        overload_conflicts = await self._check_instructor_overload(schedule)
        conflicts.extend(overload_conflicts)

        # Check room capacity
        capacity_conflicts = await self._check_room_capacity(schedule)
        conflicts.extend(capacity_conflicts)

        self.conflicts = conflicts
        return conflicts

    async def _check_instructor_overlap(self, schedule) -> List[Conflict]:
        """Check if instructor has overlapping classes."""
        from app.models.schedule import Schedule

        stmt = select(Schedule).where(
            Schedule.instructor_id == schedule.instructor_id,
            Schedule.semester_id == schedule.semester_id,
            Schedule.id != schedule.id,
            Schedule.day_of_week == schedule.day_of_week,
        )
        result = await self.db.execute(stmt)
        other_schedules = result.scalars().all()

        conflicts = []
        slot1 = TimeSlot(schedule.day_of_week, schedule.start_time, schedule.end_time)

        for other in other_schedules:
            slot2 = TimeSlot(other.day_of_week, other.start_time, other.end_time)
            if slot1.overlaps_with(slot2):
                conflict = Conflict(
                    conflict_type=ConflictType.INSTRUCTOR_OVERLAP,
                    schedule_ids=[schedule.id, other.id],
                    description=f"Instructor {schedule.instructor.user.first_name} "
                    f"has overlapping classes",
                    resolution_suggestion="Reschedule one of the classes to a different time",
                    severity=5,
                )
                conflicts.append(conflict)

        return conflicts

    async def _check_room_overlap(self, schedule) -> List[Conflict]:
        """Check if room is double-booked."""
        from app.models.schedule import Schedule

        stmt = select(Schedule).where(
            Schedule.room_id == schedule.room_id,
            Schedule.semester_id == schedule.semester_id,
            Schedule.id != schedule.id,
            Schedule.day_of_week == schedule.day_of_week,
        )
        result = await self.db.execute(stmt)
        other_schedules = result.scalars().all()

        conflicts = []
        slot1 = TimeSlot(schedule.day_of_week, schedule.start_time, schedule.end_time)

        for other in other_schedules:
            slot2 = TimeSlot(other.day_of_week, other.start_time, other.end_time)
            if slot1.overlaps_with(slot2):
                conflict = Conflict(
                    conflict_type=ConflictType.ROOM_OVERLAP,
                    schedule_ids=[schedule.id, other.id],
                    description=f"Room {schedule.room.code} is double-booked",
                    resolution_suggestion="Move one class to a different room or time",
                    severity=5,
                )
                conflicts.append(conflict)

        return conflicts

    async def _check_section_overlap(self, schedule) -> List[Conflict]:
        """Check if section has overlapping classes."""
        from app.models.schedule import Schedule

        stmt = select(Schedule).where(
            Schedule.section_id == schedule.section_id,
            Schedule.semester_id == schedule.semester_id,
            Schedule.id != schedule.id,
            Schedule.day_of_week == schedule.day_of_week,
        )
        result = await self.db.execute(stmt)
        other_schedules = result.scalars().all()

        conflicts = []
        slot1 = TimeSlot(schedule.day_of_week, schedule.start_time, schedule.end_time)

        for other in other_schedules:
            slot2 = TimeSlot(other.day_of_week, other.start_time, other.end_time)
            if slot1.overlaps_with(slot2):
                conflict = Conflict(
                    conflict_type=ConflictType.SECTION_OVERLAP,
                    schedule_ids=[schedule.id, other.id],
                    description=f"Section {schedule.section.code} has students "
                    f"in overlapping classes",
                    resolution_suggestion="Reschedule one of the classes",
                    severity=5,
                )
                conflicts.append(conflict)

        return conflicts

    async def _check_instructor_overload(self, schedule) -> List[Conflict]:
        """Check if instructor exceeds maximum teaching hours."""
        from app.models.schedule import Schedule

        stmt = select(Schedule).where(
            Schedule.instructor_id == schedule.instructor_id,
            Schedule.semester_id == schedule.semester_id,
        )
        result = await self.db.execute(stmt)
        schedules = result.scalars().all()

        total_hours = sum(
            s.course.hours_per_week for s in schedules
        )
        max_hours = schedule.instructor.max_hours_per_week

        conflicts = []
        if total_hours > max_hours:
            conflict = Conflict(
                conflict_type=ConflictType.INSTRUCTOR_OVERLOAD,
                schedule_ids=[schedule.id],
                description=f"Instructor {schedule.instructor.user.first_name} "
                f"exceeds maximum hours ({total_hours}/{max_hours})",
                resolution_suggestion="Assign some courses to another instructor",
                severity=4,
            )
            conflicts.append(conflict)

        return conflicts

    async def _check_room_capacity(self, schedule) -> List[Conflict]:
        """Check if class size exceeds room capacity."""
        section_size = schedule.section.current_enrollment
        room_capacity = schedule.room.capacity

        conflicts = []
        if section_size > room_capacity:
            conflict = Conflict(
                conflict_type=ConflictType.ROOM_CAPACITY,
                schedule_ids=[schedule.id],
                description=f"Section size ({section_size}) exceeds room capacity "
                f"({room_capacity})",
                resolution_suggestion="Use a larger room or split the section",
                severity=3,
            )
            conflicts.append(conflict)

        return conflicts

    async def generate_optimal_schedule(
        self,
        semester_id: int,
        strategy: str = "balanced",
    ) -> Dict:
        """Generate an optimal schedule using given strategy.

        Strategies:
        - balanced: Even distribution of classes across days/times
        - compact: Minimize gaps between classes
        - instructor_preferred: Follow instructor preferences
        """
        from app.models.schedule import Schedule
        from app.models.section import Section
        from app.models.course import Course
        from app.models.instructor import Instructor
        from app.models.room import Room

        # Fetch all data
        stmt = select(Section).where(Section.id.in_([
            r[0] for r in await self.db.execute(
                select(Section.id)
            )
        ]))
        result = await self.db.execute(stmt)
        sections = result.scalars().all()

        generated_schedules = []
        unscheduled = []

        for section in sections:
            # Get courses for this section's program
            course_stmt = select(Course).where(
                Course.program_id == section.program_id
            )
            course_result = await self.db.execute(course_stmt)
            courses = course_result.scalars().all()

            for course in courses:
                # Find available instructor
                instructor = await self._find_available_instructor(
                    course, semester_id
                )
                if not instructor:
                    unscheduled.append({
                        "section_id": section.id,
                        "course_id": course.id,
                        "reason": "No available instructor",
                    })
                    continue

                # Find available room
                room = await self._find_available_room(
                    course, section
                )
                if not room:
                    unscheduled.append({
                        "section_id": section.id,
                        "course_id": course.id,
                        "reason": "No available room",
                    })
                    continue

                # Find available time slot
                time_slot = await self._find_available_timeslot(
                    instructor, room, course, strategy
                )
                if not time_slot:
                    unscheduled.append({
                        "section_id": section.id,
                        "course_id": course.id,
                        "reason": "No available time slot",
                    })
                    continue

                # Create schedule
                schedule = Schedule(
                    code=self._generate_schedule_code(course, section),
                    semester_id=semester_id,
                    section_id=section.id,
                    course_id=course.id,
                    instructor_id=instructor.id,
                    room_id=room.id,
                    day_of_week=time_slot.day_of_week,
                    start_time=time_slot.start_time,
                    end_time=time_slot.end_time,
                    status="draft",
                )
                generated_schedules.append(schedule)

        return {
            "generated": len(generated_schedules),
            "unscheduled": unscheduled,
            "schedules": generated_schedules,
        }

    async def _find_available_instructor(
        self, course, semester_id
    ) -> Optional:
        """Find an available instructor for a course."""
        from app.models.instructor import Instructor
        from app.models.schedule import Schedule

        stmt = select(Instructor).where(
            Instructor.department == course.program.department
        )
        result = await self.db.execute(stmt)
        instructors = result.scalars().all()

        for instructor in instructors:
            # Check if under max hours
            schedule_stmt = select(Schedule).where(
                Schedule.instructor_id == instructor.id,
                Schedule.semester_id == semester_id,
            )
            sched_result = await self.db.execute(schedule_stmt)
            schedules = sched_result.scalars().all()

            total_hours = sum(
                s.course.hours_per_week for s in schedules
            )
            if total_hours + course.hours_per_week <= instructor.max_hours_per_week:
                return instructor

        return None

    async def _find_available_room(
        self, course, section
    ) -> Optional:
        """Find an available room suitable for the course."""
        from app.models.room import Room

        # Find rooms with sufficient capacity
        stmt = select(Room).where(
            Room.capacity >= section.capacity,
            Room.is_lab == course.is_lab,
        )
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def _find_available_timeslot(
        self, instructor, room, course, strategy: str
    ) -> Optional[TimeSlot]:
        """Find an available time slot using given strategy."""
        from app.models.schedule import Schedule

        # Generate candidate slots based on strategy
        if strategy == "compact":
            candidates = self._generate_compact_slots()
        elif strategy == "instructor_preferred":
            candidates = self._generate_preferred_slots()
        else:  # balanced
            candidates = self._generate_balanced_slots()

        for slot in candidates:
            # Check if slot is free for instructor
            instructor_stmt = select(Schedule).where(
                Schedule.instructor_id == instructor.id,
                Schedule.day_of_week == slot.day_of_week,
            )
            instructor_result = await self.db.execute(instructor_stmt)
            instructor_schedules = instructor_result.scalars().all()

            instructor_free = all(
                not slot.overlaps_with(
                    TimeSlot(s.day_of_week, s.start_time, s.end_time)
                )
                for s in instructor_schedules
            )

            if not instructor_free:
                continue

            # Check if slot is free for room
            room_stmt = select(Schedule).where(
                Schedule.room_id == room.id,
                Schedule.day_of_week == slot.day_of_week,
            )
            room_result = await self.db.execute(room_stmt)
            room_schedules = room_result.scalars().all()

            room_free = all(
                not slot.overlaps_with(
                    TimeSlot(s.day_of_week, s.start_time, s.end_time)
                )
                for s in room_schedules
            )

            if room_free:
                return slot

        return None

    def _generate_balanced_slots(self) -> List[TimeSlot]:
        """Generate balanced time slots (even distribution)."""
        slots = []
        hours = [9, 10, 11, 13, 14, 15, 16]  # 9AM-5PM with lunch break
        for day in range(5):  # Monday-Friday
            for hour in hours:
                slots.append(
                    TimeSlot(
                        day_of_week=day,
                        start_time=time(hour, 0),
                        end_time=time(hour + 1, 30),
                    )
                )
        return slots

    def _generate_compact_slots(self) -> List[TimeSlot]:
        """Generate compact time slots (minimize gaps)."""
        slots = []
        hours = [9, 10, 11, 13, 14, 15]  # Compact schedule
        for day in range(5):
            for hour in hours:
                slots.append(
                    TimeSlot(
                        day_of_week=day,
                        start_time=time(hour, 0),
                        end_time=time(hour + 1, 30),
                    )
                )
        return slots

    def _generate_preferred_slots(self) -> List[TimeSlot]:
        """Generate slots based on preferences."""
        # Prioritize morning and early afternoon
        slots = []
        preferred_hours = [9, 10, 13, 14]  # Morning and early afternoon
        for day in range(5):
            for hour in preferred_hours:
                slots.append(
                    TimeSlot(
                        day_of_week=day,
                        start_time=time(hour, 0),
                        end_time=time(hour + 1, 30),
                    )
                )
        return slots

    def _generate_schedule_code(self, course, section: str) -> str:
        """Generate unique schedule code."""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"{course.code}-{section.code}-{timestamp}"

    async def get_ai_suggestions(
        self, conflict: Conflict
    ) -> List[str]:
        """Get AI-powered suggestions for resolving conflicts."""
        suggestions = []

        if conflict.conflict_type == ConflictType.INSTRUCTOR_OVERLAP:
            suggestions = [
                "Move one class to a different time slot",
                "Split the course across two instructors",
                "Offer the course at a different time",
                "Combine sections and find larger room",
            ]
        elif conflict.conflict_type == ConflictType.ROOM_OVERLAP:
            suggestions = [
                "Assign different room with same capacity",
                "Move one class to different time",
                "Use virtual/hybrid delivery for one class",
                "Split class into two time slots",
            ]
        elif conflict.conflict_type == ConflictType.INSTRUCTOR_OVERLOAD:
            suggestions = [
                "Assign some courses to another instructor",
                "Reduce course load for this semester",
                "Hire additional instructor",
                "Offer online section to distribute load",
            ]
        elif conflict.conflict_type == ConflictType.ROOM_CAPACITY:
            suggestions = [
                "Use a larger room",
                "Split section into two smaller classes",
                "Offer online/hybrid option",
                "Use multiple rooms and rotate students",
            ]

        return suggestions
