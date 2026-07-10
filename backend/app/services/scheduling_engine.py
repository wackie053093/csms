"""Advanced scheduling engine for CSMS."""

import logging
from datetime import datetime, time, timedelta
from typing import List, Dict, Optional, Tuple
from enum import Enum

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.db.models import (
    Schedule, Conflict, Instructor, Room, Section,
    Course, Semester, TimeSlot
)
from app.schemas.schedule import ScheduleCreate, ScheduleUpdate
from app.schemas.conflict import ConflictCreate

logger = logging.getLogger(__name__)


class OptimizationStrategy(str, Enum):
    """Optimization strategies for scheduling."""
    BALANCED = "balanced"
    COMPACT = "compact"
    INSTRUCTOR_PREFERRED = "instructor_preferred"
    ROOM_OPTIMIZED = "room_optimized"


class SchedulingEngine:
    """Engine for automated schedule generation and optimization."""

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
        instructor_preferences: Optional[Dict] = None
    ) -> Tuple[List[Schedule], List[Conflict]]:
        """Generate optimized schedule for semester.
        
        Args:
            semester_id: Semester ID
            strategy: Optimization strategy to use
            instructor_preferences: Instructor scheduling preferences
            
        Returns:
            Tuple of created schedules and detected conflicts
        """
        logger.info(f"Generating schedule for semester {semester_id} with strategy {strategy}")
        
        # Get semester data
        semester = self.db.query(Semester).filter(
            Semester.id == semester_id
        ).first()
        
        if not semester:
            raise ValueError(f"Semester {semester_id} not found")
        
        # Get all courses that need scheduling
        courses_to_schedule = self.db.query(Course).filter(
            Course.semester_id == semester_id
        ).all()
        
        schedules = []
        self.conflicts = []
        
        # Generate schedule based on strategy
        if strategy == OptimizationStrategy.BALANCED:
            schedules = self._generate_balanced_schedule(
                semester, courses_to_schedule
            )
        elif strategy == OptimizationStrategy.COMPACT:
            schedules = self._generate_compact_schedule(
                semester, courses_to_schedule
            )
        elif strategy == OptimizationStrategy.INSTRUCTOR_PREFERRED:
            schedules = self._generate_preferred_schedule(
                semester, courses_to_schedule, instructor_preferences
            )
        elif strategy == OptimizationStrategy.ROOM_OPTIMIZED:
            schedules = self._generate_room_optimized_schedule(
                semester, courses_to_schedule
            )
        
        # Detect conflicts in generated schedule
        for schedule in schedules:
            self._detect_conflicts(schedule)
        
        logger.info(f"Generated {len(schedules)} schedules with {len(self.conflicts)} conflicts")
        return schedules, self.conflicts

    def _generate_balanced_schedule(
        self,
        semester: Semester,
        courses: List[Course]
    ) -> List[Schedule]:
        """Generate balanced schedule distribution."""
        schedules = []
        time_slots = self._get_available_time_slots()
        
        for idx, course in enumerate(courses):
            # Distribute courses evenly across time slots
            time_slot = time_slots[idx % len(time_slots)]
            
            # Find available instructor
            instructor = self._find_available_instructor(
                course, time_slot
            )
            if not instructor:
                continue
            
            # Find suitable room
            room = self._find_suitable_room(
                course, time_slot
            )
            if not room:
                continue
            
            # Create schedule
            schedule = Schedule(
                code=f"SCHED-{semester.id}-{course.id}",
                semester_id=semester.id,
                section_id=course.section_id,
                course_id=course.id,
                instructor_id=instructor.id,
                room_id=room.id,
                day_of_week=time_slot["day"],
                start_time=time_slot["start"],
                end_time=time_slot["end"],
                status="draft"
            )
            schedules.append(schedule)
            self.db.add(schedule)
        
        self.db.commit()
        return schedules

    def _generate_compact_schedule(
        self,
        semester: Semester,
        courses: List[Course]
    ) -> List[Schedule]:
        """Generate compact schedule with minimal gaps."""
        schedules = []
        
        # Sort courses by hours per week (descending)
        sorted_courses = sorted(
            courses,
            key=lambda c: c.hours_per_week,
            reverse=True
        )
        
        for course in sorted_courses:
            # Find earliest available slot
            time_slot = self._find_earliest_available_slot(course)
            
            instructor = self._find_available_instructor(
                course, time_slot
            )
            room = self._find_suitable_room(course, time_slot)
            
            if instructor and room:
                schedule = Schedule(
                    code=f"SCHED-{semester.id}-{course.id}",
                    semester_id=semester.id,
                    section_id=course.section_id,
                    course_id=course.id,
                    instructor_id=instructor.id,
                    room_id=room.id,
                    day_of_week=time_slot["day"],
                    start_time=time_slot["start"],
                    end_time=time_slot["end"],
                    status="draft"
                )
                schedules.append(schedule)
                self.db.add(schedule)
        
        self.db.commit()
        return schedules

    def _generate_preferred_schedule(
        self,
        semester: Semester,
        courses: List[Course],
        preferences: Optional[Dict]
    ) -> List[Schedule]:
        """Generate schedule respecting instructor preferences."""
        schedules = []
        preferences = preferences or {}
        
        for course in courses:
            instructor = self.db.query(Instructor).filter(
                Instructor.id == course.instructor_id
            ).first()
            
            if not instructor:
                continue
            
            # Get instructor's preferred times
            pref_times = preferences.get(instructor.id, [])
            
            # Find slot matching preferences
            time_slot = None
            if pref_times:
                time_slot = self._find_preferred_slot(
                    instructor, pref_times, course
                )
            
            if not time_slot:
                time_slot = self._find_earliest_available_slot(course)
            
            room = self._find_suitable_room(course, time_slot)
            
            if room and time_slot:
                schedule = Schedule(
                    code=f"SCHED-{semester.id}-{course.id}",
                    semester_id=semester.id,
                    section_id=course.section_id,
                    course_id=course.id,
                    instructor_id=instructor.id,
                    room_id=room.id,
                    day_of_week=time_slot["day"],
                    start_time=time_slot["start"],
                    end_time=time_slot["end"],
                    status="draft"
                )
                schedules.append(schedule)
                self.db.add(schedule)
        
        self.db.commit()
        return schedules

    def _generate_room_optimized_schedule(
        self,
        semester: Semester,
        courses: List[Course]
    ) -> List[Schedule]:
        """Generate schedule optimizing room utilization."""
        schedules = []
        
        # Get rooms sorted by utilization
        rooms = self.db.query(Room).all()
        room_utilization = self._calculate_room_utilization(rooms)
        sorted_rooms = sorted(
            rooms,
            key=lambda r: room_utilization.get(r.id, 0)
        )
        
        for idx, course in enumerate(courses):
            # Assign to least utilized room
            room = sorted_rooms[idx % len(sorted_rooms)]
            
            # Find available time
            time_slot = self._find_room_available_time(room, course)
            
            instructor = self._find_available_instructor(
                course, time_slot
            )
            
            if instructor and time_slot:
                schedule = Schedule(
                    code=f"SCHED-{semester.id}-{course.id}",
                    semester_id=semester.id,
                    section_id=course.section_id,
                    course_id=course.id,
                    instructor_id=instructor.id,
                    room_id=room.id,
                    day_of_week=time_slot["day"],
                    start_time=time_slot["start"],
                    end_time=time_slot["end"],
                    status="draft"
                )
                schedules.append(schedule)
                self.db.add(schedule)
        
        self.db.commit()
        return schedules

    def _detect_conflicts(self, schedule: Schedule) -> None:
        """Detect all conflicts for a schedule."""
        conflicts_found = []
        
        # Check instructor overlap
        if self._check_instructor_overlap(schedule):
            conflicts_found.append({
                "type": "instructor_overlap",
                "description": f"Instructor {schedule.instructor.user.first_name} has overlapping schedule"
            })
        
        # Check room overlap
        if self._check_room_overlap(schedule):
            conflicts_found.append({
                "type": "room_overlap",
                "description": f"Room {schedule.room.name} is double-booked"
            })
        
        # Check section overlap
        if self._check_section_overlap(schedule):
            conflicts_found.append({
                "type": "section_overlap",
                "description": f"Section {schedule.section.name} has overlapping classes"
            })
        
        # Check instructor overload
        if self._check_instructor_overload(schedule):
            conflicts_found.append({
                "type": "instructor_overload",
                "description": f"Instructor exceeds maximum hours per week"
            })
        
        # Check room capacity
        if self._check_room_capacity(schedule):
            conflicts_found.append({
                "type": "room_capacity",
                "description": f"Class size exceeds room capacity"
            })
        
        # Save conflicts
        for conflict_data in conflicts_found:
            conflict = Conflict(
                schedule_id=schedule.id,
                conflict_type=conflict_data["type"],
                description=conflict_data["description"],
                is_resolved=False
            )
            self.conflicts.append(conflict)
            self.db.add(conflict)
        
        if conflicts_found:
            schedule.has_conflict = True
        
        self.db.commit()

    def _check_instructor_overlap(self, schedule: Schedule) -> bool:
        """Check if instructor has overlapping schedule."""
        overlapping = self.db.query(Schedule).filter(
            and_(
                Schedule.instructor_id == schedule.instructor_id,
                Schedule.id != schedule.id,
                Schedule.day_of_week == schedule.day_of_week,
                Schedule.start_time < schedule.end_time,
                Schedule.end_time > schedule.start_time
            )
        ).first()
        
        return overlapping is not None

    def _check_room_overlap(self, schedule: Schedule) -> bool:
        """Check if room is double-booked."""
        overlapping = self.db.query(Schedule).filter(
            and_(
                Schedule.room_id == schedule.room_id,
                Schedule.id != schedule.id,
                Schedule.day_of_week == schedule.day_of_week,
                Schedule.start_time < schedule.end_time,
                Schedule.end_time > schedule.start_time
            )
        ).first()
        
        return overlapping is not None

    def _check_section_overlap(self, schedule: Schedule) -> bool:
        """Check if section has overlapping classes."""
        overlapping = self.db.query(Schedule).filter(
            and_(
                Schedule.section_id == schedule.section_id,
                Schedule.id != schedule.id,
                Schedule.day_of_week == schedule.day_of_week,
                Schedule.start_time < schedule.end_time,
                Schedule.end_time > schedule.start_time
            )
        ).first()
        
        return overlapping is not None

    def _check_instructor_overload(self, schedule: Schedule) -> bool:
        """Check if instructor exceeds max hours."""
        instructor = schedule.instructor
        
        total_hours = self.db.query(Schedule).filter(
            Schedule.instructor_id == instructor.id,
            Schedule.semester_id == schedule.semester_id
        ).count() * 1.5  # Assuming 1.5 hours per class
        
        return total_hours > instructor.max_hours_per_week

    def _check_room_capacity(self, schedule: Schedule) -> bool:
        """Check if class exceeds room capacity."""
        if not schedule.section:
            return False
        
        return schedule.section.current_enrollment > schedule.room.capacity

    def _find_available_instructor(
        self,
        course: Course,
        time_slot: Dict
    ) -> Optional[Instructor]:
        """Find available instructor for course."""
        # Get instructors for this course
        instructors = self.db.query(Instructor).filter(
            Instructor.department == course.program.department
        ).all()
        
        for instructor in instructors:
            # Check if available at this time
            if not self._check_instructor_overlap_with_time(
                instructor, time_slot
            ):
                if instructor.current_load < instructor.max_hours_per_week:
                    return instructor
        
        return None

    def _find_suitable_room(
        self,
        course: Course,
        time_slot: Dict
    ) -> Optional[Room]:
        """Find suitable room for course."""
        rooms = self.db.query(Room).filter(
            Room.capacity >= course.program.default_section_size
        ).all()
        
        for room in rooms:
            # Check if available at this time
            if not self._check_room_overlap_with_time(room, time_slot):
                return room
        
        return None

    def _get_available_time_slots(self) -> List[Dict]:
        """Get all available time slots."""
        time_slots = self.db.query(TimeSlot).filter(
            TimeSlot.is_available == True
        ).all()
        
        return [{
            "day": slot.day_of_week,
            "start": slot.start_time,
            "end": slot.end_time
        } for slot in time_slots]

    def _find_earliest_available_slot(
        self,
        course: Course
    ) -> Dict:
        """Find earliest available time slot."""
        time_slots = self._get_available_time_slots()
        return time_slots[0] if time_slots else {
            "day": 0,
            "start": time(9, 0),
            "end": time(10, 30)
        }

    def _find_preferred_slot(
        self,
        instructor: Instructor,
        preferences: List[Dict],
        course: Course
    ) -> Optional[Dict]:
        """Find time slot matching preferences."""
        for pref in preferences:
            if not self._check_instructor_overlap_with_time(instructor, pref):
                return pref
        return None

    def _find_room_available_time(
        self,
        room: Room,
        course: Course
    ) -> Dict:
        """Find available time for specific room."""
        time_slots = self._get_available_time_slots()
        
        for slot in time_slots:
            if not self._check_room_overlap_with_time(room, slot):
                return slot
        
        return time_slots[0] if time_slots else {
            "day": 0,
            "start": time(9, 0),
            "end": time(10, 30)
        }

    def _check_instructor_overlap_with_time(
        self,
        instructor: Instructor,
        time_slot: Dict
    ) -> bool:
        """Check if instructor has schedule at time."""
        return self.db.query(Schedule).filter(
            and_(
                Schedule.instructor_id == instructor.id,
                Schedule.day_of_week == time_slot["day"],
                Schedule.start_time < time_slot["end"],
                Schedule.end_time > time_slot["start"]
            )
        ).first() is not None

    def _check_room_overlap_with_time(
        self,
        room: Room,
        time_slot: Dict
    ) -> bool:
        """Check if room has schedule at time."""
        return self.db.query(Schedule).filter(
            and_(
                Schedule.room_id == room.id,
                Schedule.day_of_week == time_slot["day"],
                Schedule.start_time < time_slot["end"],
                Schedule.end_time > time_slot["start"]
            )
        ).first() is not None

    def _calculate_room_utilization(
        self,
        rooms: List[Room]
    ) -> Dict[int, float]:
        """Calculate utilization percentage for each room."""
        utilization = {}
        
        for room in rooms:
            scheduled = self.db.query(Schedule).filter(
                Schedule.room_id == room.id
            ).count()
            total_slots = 50  # Assume 50 available slots
            utilization[room.id] = (scheduled / total_slots) * 100
        
        return utilization

    def optimize_existing_schedule(
        self,
        semester_id: int,
        strategy: OptimizationStrategy = OptimizationStrategy.BALANCED
    ) -> Tuple[List[Schedule], List[Conflict]]:
        """Optimize existing schedule by rearranging classes."""
        logger.info(f"Optimizing existing schedule for semester {semester_id}")
        
        # Get existing schedules
        existing_schedules = self.db.query(Schedule).filter(
            Schedule.semester_id == semester_id
        ).all()
        
        if not existing_schedules:
            return [], []
        
        # Remove existing schedules
        for schedule in existing_schedules:
            self.db.delete(schedule)
        self.db.commit()
        
        # Get courses
        courses = list(set([s.course for s in existing_schedules]))
        
        # Regenerate with new strategy
        semester = self.db.query(Semester).filter(
            Semester.id == semester_id
        ).first()
        
        return self.generate_schedule(semester_id, strategy)

    def get_conflict_resolution_suggestions(
        self,
        conflict: Conflict
    ) -> List[Dict]:
        """Get AI-powered suggestions to resolve conflict."""
        suggestions = []
        
        if conflict.conflict_type == "instructor_overlap":
            suggestions = self._suggest_instructor_overlap_resolution(conflict)
        elif conflict.conflict_type == "room_overlap":
            suggestions = self._suggest_room_overlap_resolution(conflict)
        elif conflict.conflict_type == "section_overlap":
            suggestions = self._suggest_section_overlap_resolution(conflict)
        elif conflict.conflict_type == "instructor_overload":
            suggestions = self._suggest_overload_resolution(conflict)
        elif conflict.conflict_type == "room_capacity":
            suggestions = self._suggest_capacity_resolution(conflict)
        
        return suggestions

    def _suggest_instructor_overlap_resolution(
        self,
        conflict: Conflict
    ) -> List[Dict]:
        """Suggest resolution for instructor overlap."""
        schedule = conflict.schedule
        suggestions = []
        
        # Find alternative time slots
        available_slots = []
        for slot in self._get_available_time_slots():
            if not self._check_instructor_overlap_with_time(
                schedule.instructor, slot
            ):
                available_slots.append(slot)
        
        for slot in available_slots[:3]:
            suggestions.append({
                "type": "reschedule",
                "description": f"Move class to {self._format_time_slot(slot)}",
                "action": f"Change to day {slot['day']}, {slot['start']}-{slot['end']}"
            })
        
        # Suggest alternative instructor
        room = schedule.room
        time_slot = {
            "day": schedule.day_of_week,
            "start": schedule.start_time,
            "end": schedule.end_time
        }
        
        alt_instructor = self._find_available_instructor(
            schedule.course, time_slot
        )
        if alt_instructor:
            suggestions.append({
                "type": "change_instructor",
                "description": f"Assign to {alt_instructor.user.first_name}",
                "action": f"Change instructor to {alt_instructor.id}"
            })
        
        return suggestions

    def _suggest_room_overlap_resolution(
        self,
        conflict: Conflict
    ) -> List[Dict]:
        """Suggest resolution for room overlap."""
        schedule = conflict.schedule
        suggestions = []
        
        # Find alternative rooms
        time_slot = {
            "day": schedule.day_of_week,
            "start": schedule.start_time,
            "end": schedule.end_time
        }
        
        rooms = self.db.query(Room).filter(
            Room.capacity >= schedule.section.current_enrollment
        ).all()
        
        for room in rooms[:3]:
            if not self._check_room_overlap_with_time(room, time_slot):
                suggestions.append({
                    "type": "change_room",
                    "description": f"Move to {room.name}",
                    "action": f"Change room to {room.id}"
                })
        
        # Find alternative times
        available_slots = []
        for slot in self._get_available_time_slots():
            if not self._check_room_overlap_with_time(
                schedule.room, slot
            ):
                available_slots.append(slot)
        
        for slot in available_slots[:2]:
            suggestions.append({
                "type": "reschedule",
                "description": f"Move to {self._format_time_slot(slot)}",
                "action": f"Change to day {slot['day']}, {slot['start']}-{slot['end']}"
            })
        
        return suggestions

    def _suggest_section_overlap_resolution(
        self,
        conflict: Conflict
    ) -> List[Dict]:
        """Suggest resolution for section overlap."""
        # Similar to room overlap
        return self._suggest_room_overlap_resolution(conflict)

    def _suggest_overload_resolution(
        self,
        conflict: Conflict
    ) -> List[Dict]:
        """Suggest resolution for instructor overload."""
        suggestions = []
        
        suggestions.append({
            "type": "manual_review",
            "description": "Manually review instructor's schedule for optimization",
            "action": "Review and confirm instructor can handle additional hours"
        })
        
        suggestions.append({
            "type": "increase_capacity",
            "description": "Request instructor to increase maximum hours",
            "action": "Update instructor's max_hours_per_week"
        })
        
        return suggestions

    def _suggest_capacity_resolution(
        self,
        conflict: Conflict
    ) -> List[Dict]:
        """Suggest resolution for room capacity."""
        schedule = conflict.schedule
        suggestions = []
        
        # Find larger rooms
        larger_rooms = self.db.query(Room).filter(
            Room.capacity >= schedule.section.current_enrollment
        ).all()
        
        for room in larger_rooms[:3]:
            suggestions.append({
                "type": "change_room",
                "description": f"Move to larger room {room.name}",
                "action": f"Change room to {room.id}"
            })
        
        # Suggest reducing section size
        suggestions.append({
            "type": "split_section",
            "description": "Split section into smaller groups",
            "action": "Create additional section and distribute students"
        })
        
        return suggestions

    def _format_time_slot(self, slot: Dict) -> str:
        """Format time slot for display."""
        days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
        day_name = days[slot["day"]] if slot["day"] < len(days) else "Unknown"
        return f"{day_name} {slot['start']}-{slot['end']}"
