"""Scheduling Engine for CSMS.

This module handles the core scheduling logic including:
- Schedule generation and optimization
- Conflict detection and resolution
- Resource allocation and balancing
"""

import logging
from datetime import datetime, time, timedelta
from typing import Dict, List, Optional, Tuple
from enum import Enum

from sqlalchemy.orm import Session

from app.models import (
    Schedule,
    Conflict,
    Instructor,
    Room,
    Course,
    Section,
    Semester,
)

logger = logging.getLogger(__name__)


class ConflictType(str, Enum):
    """Types of scheduling conflicts."""
    INSTRUCTOR_OVERLAP = "instructor_overlap"
    ROOM_OVERLAP = "room_overlap"
    SECTION_OVERLAP = "section_overlap"
    INSTRUCTOR_OVERLOAD = "instructor_overload"
    ROOM_CAPACITY = "room_capacity"
    OTHER = "other"


class OptimizationStrategy(str, Enum):
    """Schedule optimization strategies."""
    BALANCED = "balanced"
    COMPACT = "compact"
    INSTRUCTOR_PREFERRED = "instructor_preferred"
    ROOM_OPTIMIZED = "room_optimized"


class SchedulingEngine:
    """Core scheduling engine for CSMS."""

    def __init__(self, db: Session):
        """Initialize scheduling engine.
        
        Args:
            db: Database session
        """
        self.db = db
        self.conflicts: List[Conflict] = []

    def generate_schedule(
        self,
        semester_id: int,
        strategy: OptimizationStrategy = OptimizationStrategy.BALANCED,
    ) -> Tuple[int, List[str]]:
        """Generate schedule for a semester.
        
        Args:
            semester_id: Semester to schedule
            strategy: Optimization strategy to use
            
        Returns:
            Tuple of (schedules_created, warnings)
        """
        logger.info(f"Starting schedule generation for semester {semester_id}")
        
        # Fetch semester and related data
        semester = self.db.query(Semester).filter(
            Semester.id == semester_id
        ).first()
        
        if not semester:
            raise ValueError(f"Semester {semester_id} not found")
        
        # Get all sections that need scheduling
        sections = self.db.query(Section).all()
        warnings = []
        schedules_created = 0
        
        # For each section, schedule their courses
        for section in sections:
            try:
                created = self._schedule_section(
                    section, semester, strategy
                )
                schedules_created += created
            except Exception as e:
                warning = f"Failed to schedule section {section.code}: {str(e)}"
                logger.warning(warning)
                warnings.append(warning)
        
        # Detect and report conflicts
        self.detect_all_conflicts(semester_id)
        
        logger.info(
            f"Schedule generation complete. "
            f"Created {schedules_created} schedules. "
            f"Found {len(self.conflicts)} conflicts."
        )
        
        return schedules_created, warnings

    def _schedule_section(
        self,
        section: Section,
        semester: Semester,
        strategy: OptimizationStrategy,
    ) -> int:
        """Schedule courses for a section.
        
        Args:
            section: Section to schedule
            semester: Semester for scheduling
            strategy: Optimization strategy
            
        Returns:
            Number of schedules created
        """
        schedules_created = 0
        
        # Get courses in section's program
        courses = self.db.query(Course).filter(
            Course.program_id == section.program_id
        ).all()
        
        # For each course, find instructor and room
        for course in courses:
            # Find available instructor
            instructor = self._find_available_instructor(
                course, semester, strategy
            )
            
            if not instructor:
                logger.warning(
                    f"No available instructor for {course.code}"
                )
                continue
            
            # Find available room and time slot
            room, day, start_time, end_time = self._find_available_slot(
                course, semester, strategy
            )
            
            if not room:
                logger.warning(
                    f"No available room/time for {course.code}"
                )
                continue
            
            # Create schedule
            schedule = Schedule(
                code=f"{course.code}-{section.code}-{day}",
                semester_id=semester.id,
                section_id=section.id,
                course_id=course.id,
                instructor_id=instructor.id,
                room_id=room.id,
                day_of_week=day,
                start_time=start_time,
                end_time=end_time,
                status="draft",
                has_conflict=False,
            )
            
            self.db.add(schedule)
            schedules_created += 1
        
        self.db.commit()
        return schedules_created

    def _find_available_instructor(
        self,
        course: Course,
        semester: Semester,
        strategy: OptimizationStrategy,
    ) -> Optional[Instructor]:
        """Find an available instructor for a course.
        
        Args:
            course: Course needing instructor
            semester: Semester for scheduling
            strategy: Selection strategy
            
        Returns:
            Available instructor or None
        """
        instructors = self.db.query(Instructor).all()
        
        for instructor in instructors:
            # Check if instructor is available
            if not self._is_instructor_available(
                instructor, course, semester
            ):
                continue
            
            # Check if instructor won't be overloaded
            if strategy == OptimizationStrategy.BALANCED:
                if instructor.current_load + course.hours_per_week > instructor.max_hours_per_week:
                    continue
            
            return instructor
        
        return None

    def _is_instructor_available(
        self,
        instructor: Instructor,
        course: Course,
        semester: Semester,
    ) -> bool:
        """Check if instructor is available for a course.
        
        Args:
            instructor: Instructor to check
            course: Course to teach
            semester: Semester
            
        Returns:
            True if available, False otherwise
        """
        # Check if instructor specializes in this course (can be relaxed)
        if instructor.specialization and course.title:
            if instructor.specialization.lower() not in course.title.lower():
                # Not specialized, but allow if no conflicts
                pass
        
        # Check for existing schedules
        existing = self.db.query(Schedule).filter(
            Schedule.instructor_id == instructor.id,
            Schedule.semester_id == semester.id,
        ).count()
        
        # Allow if load is reasonable
        return existing < 5  # Max 5 classes per instructor per semester

    def _find_available_slot(
        self,
        course: Course,
        semester: Semester,
        strategy: OptimizationStrategy,
    ) -> Tuple[Optional[object], int, time, time]:
        """Find available room and time slot for a course.
        
        Args:
            course: Course needing slot
            semester: Semester
            strategy: Selection strategy
            
        Returns:
            Tuple of (room, day_of_week, start_time, end_time) or (None, ...)
        """
        rooms = self.db.query(Room).filter(
            Room.capacity >= 30  # Assume typical class size
        ).all()
        
        # Try different time slots
        for day in range(5):  # Monday-Friday
            for hour in range(8, 17):  # 8 AM to 5 PM
                start_time = time(hour, 0)
                end_time = time(hour + 1, 30)  # 1.5 hour class
                
                # Find room available at this time
                for room in rooms:
                    if self._is_slot_available(
                        room, day, start_time, end_time, semester
                    ):
                        return room, day, start_time, end_time
        
        return None, 0, time(8, 0), time(9, 30)

    def _is_slot_available(
        self,
        room: object,
        day: int,
        start_time: time,
        end_time: time,
        semester: object,
    ) -> bool:
        """Check if a room/time slot is available.
        
        Args:
            room: Room to check
            day: Day of week (0-4)
            start_time: Start time
            end_time: End time
            semester: Semester
            
        Returns:
            True if available, False otherwise
        """
        # Check for existing schedules in this room at this time
        conflicts = self.db.query(Schedule).filter(
            Schedule.room_id == room.id,
            Schedule.day_of_week == day,
            Schedule.semester_id == semester.id,
            Schedule.start_time < end_time,
            Schedule.end_time > start_time,
        ).count()
        
        return conflicts == 0

    def detect_all_conflicts(self, semester_id: int) -> List[Conflict]:
        """Detect all conflicts in a semester.
        
        Args:
            semester_id: Semester to check
            
        Returns:
            List of detected conflicts
        """
        self.conflicts = []
        schedules = self.db.query(Schedule).filter(
            Schedule.semester_id == semester_id
        ).all()
        
        for schedule in schedules:
            self._check_schedule_conflicts(schedule)
        
        logger.info(f"Detected {len(self.conflicts)} conflicts")
        return self.conflicts

    def _check_schedule_conflicts(self, schedule: Schedule) -> None:
        """Check a schedule for conflicts.
        
        Args:
            schedule: Schedule to check
        """
        # Check instructor overlap
        if self._has_instructor_overlap(schedule):
            self._create_conflict(
                schedule,
                ConflictType.INSTRUCTOR_OVERLAP,
                "Instructor has overlapping classes",
            )
        
        # Check room overlap
        if self._has_room_overlap(schedule):
            self._create_conflict(
                schedule,
                ConflictType.ROOM_OVERLAP,
                "Room is double-booked",
            )
        
        # Check section overlap
        if self._has_section_overlap(schedule):
            self._create_conflict(
                schedule,
                ConflictType.SECTION_OVERLAP,
                "Section has overlapping classes",
            )
        
        # Check instructor overload
        if self._is_instructor_overloaded(schedule):
            self._create_conflict(
                schedule,
                ConflictType.INSTRUCTOR_OVERLOAD,
                "Instructor exceeds maximum hours",
            )
        
        # Check room capacity
        if schedule.room.capacity < 30:  # Typical class size
            self._create_conflict(
                schedule,
                ConflictType.ROOM_CAPACITY,
                "Room capacity is too small for class",
            )

    def _has_instructor_overlap(self, schedule: Schedule) -> bool:
        """Check if instructor has overlapping schedule.
        
        Args:
            schedule: Schedule to check
            
        Returns:
            True if overlap exists, False otherwise
        """
        overlaps = self.db.query(Schedule).filter(
            Schedule.instructor_id == schedule.instructor_id,
            Schedule.day_of_week == schedule.day_of_week,
            Schedule.id != schedule.id,
            Schedule.start_time < schedule.end_time,
            Schedule.end_time > schedule.start_time,
        ).count()
        
        return overlaps > 0

    def _has_room_overlap(self, schedule: Schedule) -> bool:
        """Check if room has overlapping schedule.
        
        Args:
            schedule: Schedule to check
            
        Returns:
            True if overlap exists, False otherwise
        """
        overlaps = self.db.query(Schedule).filter(
            Schedule.room_id == schedule.room_id,
            Schedule.day_of_week == schedule.day_of_week,
            Schedule.id != schedule.id,
            Schedule.start_time < schedule.end_time,
            Schedule.end_time > schedule.start_time,
        ).count()
        
        return overlaps > 0

    def _has_section_overlap(self, schedule: Schedule) -> bool:
        """Check if section has overlapping schedule.
        
        Args:
            schedule: Schedule to check
            
        Returns:
            True if overlap exists, False otherwise
        """
        overlaps = self.db.query(Schedule).filter(
            Schedule.section_id == schedule.section_id,
            Schedule.day_of_week == schedule.day_of_week,
            Schedule.id != schedule.id,
            Schedule.start_time < schedule.end_time,
            Schedule.end_time > schedule.start_time,
        ).count()
        
        return overlaps > 0

    def _is_instructor_overloaded(self, schedule: Schedule) -> bool:
        """Check if instructor is overloaded.
        
        Args:
            schedule: Schedule to check
            
        Returns:
            True if overloaded, False otherwise
        """
        instructor = schedule.instructor
        total_hours = 0
        
        schedules = self.db.query(Schedule).filter(
            Schedule.instructor_id == instructor.id,
            Schedule.semester_id == schedule.semester_id,
        ).all()
        
        for s in schedules:
            total_hours += s.course.hours_per_week
        
        return total_hours > instructor.max_hours_per_week

    def _create_conflict(
        self,
        schedule: Schedule,
        conflict_type: ConflictType,
        description: str,
    ) -> None:
        """Create a conflict record.
        
        Args:
            schedule: Schedule with conflict
            conflict_type: Type of conflict
            description: Conflict description
        """
        # Check if conflict already exists
        existing = self.db.query(Conflict).filter(
            Conflict.schedule_id == schedule.id,
            Conflict.conflict_type == conflict_type,
        ).first()
        
        if existing:
            return
        
        conflict = Conflict(
            schedule_id=schedule.id,
            conflict_type=conflict_type,
            description=description,
            resolution_suggestion=self._get_suggestion(conflict_type),
            is_resolved=False,
        )
        
        self.db.add(conflict)
        schedule.has_conflict = True
        self.db.commit()
        
        self.conflicts.append(conflict)
        logger.warning(f"Conflict detected: {description}")

    def _get_suggestion(self, conflict_type: ConflictType) -> str:
        """Get resolution suggestion for a conflict type.
        
        Args:
            conflict_type: Type of conflict
            
        Returns:
            Suggested resolution
        """
        suggestions = {
            ConflictType.INSTRUCTOR_OVERLAP: "Reassign one class to a different instructor",
            ConflictType.ROOM_OVERLAP: "Move one class to a different room or time",
            ConflictType.SECTION_OVERLAP: "Adjust section schedule or split section",
            ConflictType.INSTRUCTOR_OVERLOAD: "Reassign classes to reduce instructor load",
            ConflictType.ROOM_CAPACITY: "Move class to larger room or split section",
            ConflictType.OTHER: "Manual review required",
        }
        return suggestions.get(conflict_type, "Manual review required")

    def resolve_conflict(
        self,
        conflict_id: int,
        resolution: str,
    ) -> bool:
        """Resolve a conflict.
        
        Args:
            conflict_id: Conflict to resolve
            resolution: Resolution action
            
        Returns:
            True if resolved successfully, False otherwise
        """
        conflict = self.db.query(Conflict).filter(
            Conflict.id == conflict_id
        ).first()
        
        if not conflict:
            return False
        
        conflict.is_resolved = True
        self.db.commit()
        logger.info(f"Conflict {conflict_id} resolved: {resolution}")
        
        return True

    def get_schedule_statistics(self, semester_id: int) -> Dict:
        """Get schedule statistics for a semester.
        
        Args:
            semester_id: Semester to analyze
            
        Returns:
            Dictionary of statistics
        """
        schedules = self.db.query(Schedule).filter(
            Schedule.semester_id == semester_id
        ).all()
        
        conflicts = self.db.query(Conflict).filter(
            Conflict.schedule_id.in_([s.id for s in schedules])
        ).all()
        
        instructors = self.db.query(Instructor).all()
        rooms = self.db.query(Room).all()
        
        # Calculate metrics
        total_schedules = len(schedules)
        total_conflicts = len(conflicts)
        conflict_rate = (total_conflicts / max(total_schedules, 1)) * 100
        
        avg_instructor_load = sum(
            i.current_load for i in instructors
        ) / max(len(instructors), 1)
        
        return {
            "total_schedules": total_schedules,
            "total_conflicts": total_conflicts,
            "conflict_rate": conflict_rate,
            "unresolved_conflicts": sum(1 for c in conflicts if not c.is_resolved),
            "average_instructor_load": avg_instructor_load,
            "total_instructors": len(instructors),
            "total_rooms": len(rooms),
        }
