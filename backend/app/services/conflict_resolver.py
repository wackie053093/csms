"""Conflict detection and resolution service."""

import logging
from typing import List, Dict, Optional
from datetime import time

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.db.models import (
    Schedule, Conflict, Instructor, Room, Section
)

logger = logging.getLogger(__name__)


class ConflictResolver:
    """Service for detecting and resolving schedule conflicts."""

    def __init__(self, db: Session):
        """Initialize conflict resolver.
        
        Args:
            db: Database session
        """
        self.db = db

    def detect_all_conflicts(self, semester_id: int) -> List[Conflict]:
        """Detect all conflicts in a semester.
        
        Args:
            semester_id: Semester to check
            
        Returns:
            List of detected conflicts
        """
        logger.info(f"Detecting conflicts for semester {semester_id}")
        
        conflicts = []
        schedules = self.db.query(Schedule).filter(
            Schedule.semester_id == semester_id
        ).all()
        
        for schedule in schedules:
            detected = self.detect_schedule_conflicts(schedule)
            conflicts.extend(detected)
        
        logger.info(f"Detected {len(conflicts)} total conflicts")
        return conflicts

    def detect_schedule_conflicts(self, schedule: Schedule) -> List[Conflict]:
        """Detect conflicts for specific schedule.
        
        Args:
            schedule: Schedule to check
            
        Returns:
            List of conflicts for this schedule
        """
        conflicts = []
        
        # Check each conflict type
        if self._has_instructor_overlap(schedule):
            conflict = Conflict(
                schedule_id=schedule.id,
                conflict_type="instructor_overlap",
                description=self._get_instructor_overlap_description(schedule),
                is_resolved=False
            )
            conflicts.append(conflict)
            self.db.add(conflict)
        
        if self._has_room_overlap(schedule):
            conflict = Conflict(
                schedule_id=schedule.id,
                conflict_type="room_overlap",
                description=self._get_room_overlap_description(schedule),
                is_resolved=False
            )
            conflicts.append(conflict)
            self.db.add(conflict)
        
        if self._has_section_overlap(schedule):
            conflict = Conflict(
                schedule_id=schedule.id,
                conflict_type="section_overlap",
                description=self._get_section_overlap_description(schedule),
                is_resolved=False
            )
            conflicts.append(conflict)
            self.db.add(conflict)
        
        if self._has_instructor_overload(schedule):
            conflict = Conflict(
                schedule_id=schedule.id,
                conflict_type="instructor_overload",
                description="Instructor exceeds maximum hours per week",
                is_resolved=False
            )
            conflicts.append(conflict)
            self.db.add(conflict)
        
        if self._has_capacity_issue(schedule):
            conflict = Conflict(
                schedule_id=schedule.id,
                conflict_type="room_capacity",
                description=self._get_capacity_issue_description(schedule),
                is_resolved=False
            )
            conflicts.append(conflict)
            self.db.add(conflict)
        
        if conflicts:
            schedule.has_conflict = True
        
        self.db.commit()
        return conflicts

    def _has_instructor_overlap(self, schedule: Schedule) -> bool:
        """Check if instructor has overlapping schedule."""
        overlapping = self.db.query(Schedule).filter(
            and_(
                Schedule.instructor_id == schedule.instructor_id,
                Schedule.id != schedule.id,
                Schedule.day_of_week == schedule.day_of_week,
                Schedule.start_time < schedule.end_time,
                Schedule.end_time > schedule.start_time,
                Schedule.semester_id == schedule.semester_id
            )
        ).first()
        
        return overlapping is not None

    def _has_room_overlap(self, schedule: Schedule) -> bool:
        """Check if room is double-booked."""
        overlapping = self.db.query(Schedule).filter(
            and_(
                Schedule.room_id == schedule.room_id,
                Schedule.id != schedule.id,
                Schedule.day_of_week == schedule.day_of_week,
                Schedule.start_time < schedule.end_time,
                Schedule.end_time > schedule.start_time,
                Schedule.semester_id == schedule.semester_id
            )
        ).first()
        
        return overlapping is not None

    def _has_section_overlap(self, schedule: Schedule) -> bool:
        """Check if section has overlapping classes."""
        overlapping = self.db.query(Schedule).filter(
            and_(
                Schedule.section_id == schedule.section_id,
                Schedule.id != schedule.id,
                Schedule.day_of_week == schedule.day_of_week,
                Schedule.start_time < schedule.end_time,
                Schedule.end_time > schedule.start_time,
                Schedule.semester_id == schedule.semester_id
            )
        ).first()
        
        return overlapping is not None

    def _has_instructor_overload(self, schedule: Schedule) -> bool:
        """Check if instructor exceeds max hours."""
        instructor = schedule.instructor
        
        total_hours = self.db.query(Schedule).filter(
            and_(
                Schedule.instructor_id == instructor.id,
                Schedule.semester_id == schedule.semester_id
            )
        ).count() * 1.5  # Assuming 1.5 hours per class
        
        return total_hours > instructor.max_hours_per_week

    def _has_capacity_issue(self, schedule: Schedule) -> bool:
        """Check if class exceeds room capacity."""
        if not schedule.section:
            return False
        
        return schedule.section.current_enrollment > schedule.room.capacity

    def _get_instructor_overlap_description(self, schedule: Schedule) -> str:
        """Get description of instructor overlap conflict."""
        overlapping = self.db.query(Schedule).filter(
            and_(
                Schedule.instructor_id == schedule.instructor_id,
                Schedule.id != schedule.id,
                Schedule.day_of_week == schedule.day_of_week,
                Schedule.start_time < schedule.end_time,
                Schedule.end_time > schedule.start_time
            )
        ).first()
        
        if overlapping:
            return (
                f"Instructor {schedule.instructor.user.first_name} "
                f"has overlapping schedule with {overlapping.course.title}"
            )
        return "Instructor overlap detected"

    def _get_room_overlap_description(self, schedule: Schedule) -> str:
        """Get description of room overlap conflict."""
        overlapping = self.db.query(Schedule).filter(
            and_(
                Schedule.room_id == schedule.room_id,
                Schedule.id != schedule.id,
                Schedule.day_of_week == schedule.day_of_week,
                Schedule.start_time < schedule.end_time,
                Schedule.end_time > schedule.start_time
            )
        ).first()
        
        if overlapping:
            return (
                f"Room {schedule.room.name} is double-booked with "
                f"{overlapping.course.title}"
            )
        return "Room overlap detected"

    def _get_section_overlap_description(self, schedule: Schedule) -> str:
        """Get description of section overlap conflict."""
        return (
            f"Section {schedule.section.name} has overlapping classes "
            f"at {self._format_time(schedule.start_time)}-"
            f"{self._format_time(schedule.end_time)}"
        )

    def _get_capacity_issue_description(self, schedule: Schedule) -> str:
        """Get description of capacity issue."""
        return (
            f"Class size ({schedule.section.current_enrollment}) "
            f"exceeds room capacity ({schedule.room.capacity})"
        )

    def _format_time(self, t: time) -> str:
        """Format time for display."""
        return t.strftime("%H:%M") if isinstance(t, time) else str(t)

    def resolve_conflict(
        self,
        conflict: Conflict,
        resolution: Dict
    ) -> bool:
        """Apply resolution to conflict.
        
        Args:
            conflict: Conflict to resolve
            resolution: Resolution details with action type and parameters
            
        Returns:
            True if resolved successfully
        """
        logger.info(f"Resolving conflict {conflict.id} with action {resolution.get('type')}")
        
        action_type = resolution.get("type")
        
        if action_type == "reschedule":
            return self._apply_reschedule(conflict, resolution)
        elif action_type == "change_room":
            return self._apply_room_change(conflict, resolution)
        elif action_type == "change_instructor":
            return self._apply_instructor_change(conflict, resolution)
        elif action_type == "split_section":
            return self._apply_section_split(conflict, resolution)
        elif action_type == "manual_override":
            return self._apply_manual_override(conflict, resolution)
        
        return False

    def _apply_reschedule(
        self,
        conflict: Conflict,
        resolution: Dict
    ) -> bool:
        """Reschedule class to different time."""
        schedule = conflict.schedule
        new_day = resolution.get("day", schedule.day_of_week)
        new_start = resolution.get("start_time", schedule.start_time)
        new_end = resolution.get("end_time", schedule.end_time)
        
        schedule.day_of_week = new_day
        schedule.start_time = new_start
        schedule.end_time = new_end
        
        self.db.commit()
        conflict.is_resolved = True
        self.db.commit()
        
        logger.info(f"Rescheduled conflict {conflict.id}")
        return True

    def _apply_room_change(
        self,
        conflict: Conflict,
        resolution: Dict
    ) -> bool:
        """Change room for class."""
        schedule = conflict.schedule
        new_room_id = resolution.get("room_id")
        
        new_room = self.db.query(Room).filter(
            Room.id == new_room_id
        ).first()
        
        if not new_room:
            return False
        
        schedule.room_id = new_room_id
        self.db.commit()
        conflict.is_resolved = True
        self.db.commit()
        
        logger.info(f"Changed room for conflict {conflict.id}")
        return True

    def _apply_instructor_change(
        self,
        conflict: Conflict,
        resolution: Dict
    ) -> bool:
        """Change instructor for class."""
        schedule = conflict.schedule
        new_instructor_id = resolution.get("instructor_id")
        
        new_instructor = self.db.query(Instructor).filter(
            Instructor.id == new_instructor_id
        ).first()
        
        if not new_instructor:
            return False
        
        schedule.instructor_id = new_instructor_id
        self.db.commit()
        conflict.is_resolved = True
        self.db.commit()
        
        logger.info(f"Changed instructor for conflict {conflict.id}")
        return True

    def _apply_section_split(
        self,
        conflict: Conflict,
        resolution: Dict
    ) -> bool:
        """Split section into smaller groups."""
        schedule = conflict.schedule
        
        # Create new section
        new_section = Section(
            code=f"{schedule.section.code}-B",
            name=f"{schedule.section.name} - Group B",
            program_id=schedule.section.program_id,
            year_level=schedule.section.year_level,
            capacity=schedule.section.capacity // 2
        )
        
        # Reduce original section capacity
        schedule.section.capacity = schedule.section.capacity // 2
        
        self.db.add(new_section)
        self.db.commit()
        
        conflict.is_resolved = True
        self.db.commit()
        
        logger.info(f"Split section for conflict {conflict.id}")
        return True

    def _apply_manual_override(
        self,
        conflict: Conflict,
        resolution: Dict
    ) -> bool:
        """Apply manual override to conflict."""
        conflict.is_resolved = True
        conflict.resolution_suggestion = resolution.get(
            "reason", "Manually resolved by administrator"
        )
        self.db.commit()
        
        logger.info(f"Manually resolved conflict {conflict.id}")
        return True

    def get_conflict_statistics(self, semester_id: int) -> Dict:
        """Get conflict statistics for semester.
        
        Args:
            semester_id: Semester ID
            
        Returns:
            Dictionary with conflict statistics
        """
        all_conflicts = self.db.query(Conflict).join(
            Schedule, Conflict.schedule_id == Schedule.id
        ).filter(
            Schedule.semester_id == semester_id
        ).all()
        
        stats = {
            "total": len(all_conflicts),
            "resolved": len([c for c in all_conflicts if c.is_resolved]),
            "unresolved": len([c for c in all_conflicts if not c.is_resolved]),
            "by_type": {}
        }
        
        for conflict in all_conflicts:
            conflict_type = conflict.conflict_type
            if conflict_type not in stats["by_type"]:
                stats["by_type"][conflict_type] = 0
            stats["by_type"][conflict_type] += 1
        
        return stats
