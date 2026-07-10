"""Tests for conflict resolver service."""

import pytest
from datetime import time
from sqlalchemy.orm import Session

from app.services.conflict_resolver import ConflictResolver
from app.db.models import (
    Schedule, Semester, Course, Instructor, Room,
    Section, Building, Program, User, Conflict
)


@pytest.fixture
def conflict_test_data(db: Session):
    """Setup test data for conflict resolver tests."""
    program = Program(
        code="CS101",
        name="Computer Science",
        department="Computer Science",
        duration_years=4,
        credits_required=120
    )
    db.add(program)
    db.flush()
    
    semester = Semester(
        code="2024-1",
        name="Spring 2024",
        start_date="2024-01-15",
        end_date="2024-05-15",
        school_year="2024",
        semester_number=1,
        is_active=True
    )
    db.add(semester)
    db.flush()
    
    course = Course(
        code="CS101",
        title="Intro to Programming",
        credits=3,
        hours_per_week=3,
        program_id=program.id,
        is_lab=False
    )
    db.add(course)
    db.flush()
    
    user = User(
        email="instructor@test.com",
        password_hash="hashed",
        first_name="John",
        last_name="Doe",
        role="instructor"
    )
    db.add(user)
    db.flush()
    
    instructor = Instructor(
        user_id=user.id,
        employee_id="EMP001",
        department="Computer Science",
        max_hours_per_week=20
    )
    db.add(instructor)
    db.flush()
    
    building = Building(
        code="BLDG001",
        name="Main Building",
        floors=5,
        total_rooms=50
    )
    db.add(building)
    db.flush()
    
    room = Room(
        code="A101",
        name="Classroom 101",
        building_id=building.id,
        floor=1,
        capacity=50
    )
    db.add(room)
    db.flush()
    
    section = Section(
        code="CS101-A",
        name="Section A",
        program_id=program.id,
        year_level=1,
        capacity=50,
        current_enrollment=45
    )
    db.add(section)
    db.commit()
    
    return {
        "semester": semester,
        "course": course,
        "instructor": instructor,
        "room": room,
        "section": section
    }


def test_detect_instructor_overlap(db: Session, conflict_test_data):
    """Test detection of instructor overlap."""
    data = conflict_test_data
    
    schedule1 = Schedule(
        code="SCHED001",
        semester_id=data["semester"].id,
        section_id=data["section"].id,
        course_id=data["course"].id,
        instructor_id=data["instructor"].id,
        room_id=data["room"].id,
        day_of_week=0,
        start_time=time(9, 0),
        end_time=time(10, 30)
    )
    db.add(schedule1)
    db.flush()
    
    schedule2 = Schedule(
        code="SCHED002",
        semester_id=data["semester"].id,
        section_id=data["section"].id,
        course_id=data["course"].id,
        instructor_id=data["instructor"].id,
        room_id=data["room"].id,
        day_of_week=0,
        start_time=time(10, 0),
        end_time=time(11, 30)
    )
    db.add(schedule2)
    db.commit()
    
    resolver = ConflictResolver(db)
    conflicts = resolver.detect_schedule_conflicts(schedule2)
    
    assert len(conflicts) > 0
    assert conflicts[0].conflict_type == "instructor_overlap"


def test_detect_room_overlap(db: Session, conflict_test_data):
    """Test detection of room overlap."""
    data = conflict_test_data
    
    user2 = User(
        email="instructor2@test.com",
        password_hash="hashed",
        first_name="Jane",
        last_name="Smith",
        role="instructor"
    )
    db.add(user2)
    db.flush()
    
    instructor2 = Instructor(
        user_id=user2.id,
        employee_id="EMP002",
        department="Computer Science",
        max_hours_per_week=20
    )
    db.add(instructor2)
    db.flush()
    
    schedule1 = Schedule(
        code="SCHED001",
        semester_id=data["semester"].id,
        section_id=data["section"].id,
        course_id=data["course"].id,
        instructor_id=data["instructor"].id,
        room_id=data["room"].id,
        day_of_week=0,
        start_time=time(9, 0),
        end_time=time(10, 30)
    )
    db.add(schedule1)
    db.flush()
    
    schedule2 = Schedule(
        code="SCHED002",
        semester_id=data["semester"].id,
        section_id=data["section"].id,
        course_id=data["course"].id,
        instructor_id=instructor2.id,
        room_id=data["room"].id,
        day_of_week=0,
        start_time=time(10, 0),
        end_time=time(11, 30)
    )
    db.add(schedule2)
    db.commit()
    
    resolver = ConflictResolver(db)
    conflicts = resolver.detect_schedule_conflicts(schedule2)
    
    assert any(c.conflict_type == "room_overlap" for c in conflicts)


def test_resolve_conflict_reschedule(db: Session, conflict_test_data):
    """Test resolving conflict by rescheduling."""
    data = conflict_test_data
    
    schedule = Schedule(
        code="SCHED001",
        semester_id=data["semester"].id,
        section_id=data["section"].id,
        course_id=data["course"].id,
        instructor_id=data["instructor"].id,
        room_id=data["room"].id,
        day_of_week=0,
        start_time=time(9, 0),
        end_time=time(10, 30)
    )
    db.add(schedule)
    db.flush()
    
    conflict = Conflict(
        schedule_id=schedule.id,
        conflict_type="instructor_overlap",
        description="Test conflict",
        is_resolved=False
    )
    db.add(conflict)
    db.commit()
    
    resolver = ConflictResolver(db)
    resolution = {
        "type": "reschedule",
        "day": 1,
        "start_time": time(14, 0),
        "end_time": time(15, 30)
    }
    
    result = resolver.resolve_conflict(conflict, resolution)
    
    assert result is True
    assert conflict.is_resolved is True
    
    # Verify schedule was updated
    updated_schedule = db.query(Schedule).filter(
        Schedule.id == schedule.id
    ).first()
    assert updated_schedule.day_of_week == 1
    assert updated_schedule.start_time == time(14, 0)


def test_get_conflict_statistics(db: Session, conflict_test_data):
    """Test getting conflict statistics."""
    data = conflict_test_data
    
    # Create schedules with conflicts
    schedule = Schedule(
        code="SCHED001",
        semester_id=data["semester"].id,
        section_id=data["section"].id,
        course_id=data["course"].id,
        instructor_id=data["instructor"].id,
        room_id=data["room"].id,
        day_of_week=0,
        start_time=time(9, 0),
        end_time=time(10, 30)
    )
    db.add(schedule)
    db.flush()
    
    conflict = Conflict(
        schedule_id=schedule.id,
        conflict_type="instructor_overlap",
        description="Test",
        is_resolved=False
    )
    db.add(conflict)
    db.commit()
    
    resolver = ConflictResolver(db)
    stats = resolver.get_conflict_statistics(data["semester"].id)
    
    assert stats["total"] >= 1
    assert stats["unresolved"] >= 1
    assert "instructor_overlap" in stats["by_type"]
