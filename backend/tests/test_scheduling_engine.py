"""Tests for scheduling engine."""

import pytest
from datetime import time
from sqlalchemy.orm import Session

from app.services.scheduling_engine import (
    SchedulingEngine,
    OptimizationStrategy
)
from app.db.models import (
    Schedule, Semester, Course, Instructor, Room,
    Section, Building, Program, User
)


@pytest.fixture
def setup_test_data(db: Session):
    """Setup test data for scheduling tests."""
    # Create program
    program = Program(
        code="CS101",
        name="Computer Science",
        department="Computer Science",
        duration_years=4,
        credits_required=120
    )
    db.add(program)
    db.flush()
    
    # Create semester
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
    
    # Create course
    course = Course(
        code="CS101",
        title="Intro to Programming",
        description="Basic programming",
        credits=3,
        hours_per_week=3,
        program_id=program.id,
        is_lab=False
    )
    db.add(course)
    db.flush()
    
    # Create user
    user = User(
        email="instructor@test.com",
        password_hash="hashed_password",
        first_name="John",
        last_name="Doe",
        role="instructor"
    )
    db.add(user)
    db.flush()
    
    # Create instructor
    instructor = Instructor(
        user_id=user.id,
        employee_id="EMP001",
        department="Computer Science",
        max_hours_per_week=20,
        current_load=0
    )
    db.add(instructor)
    db.flush()
    
    # Create building
    building = Building(
        code="BLDG001",
        name="Main Building",
        floors=5,
        total_rooms=50
    )
    db.add(building)
    db.flush()
    
    # Create room
    room = Room(
        code="A101",
        name="Classroom 101",
        building_id=building.id,
        floor=1,
        capacity=50,
        room_type="classroom"
    )
    db.add(room)
    db.flush()
    
    # Create section
    section = Section(
        code="CS101-A",
        name="Section A",
        program_id=program.id,
        year_level=1,
        capacity=50,
        current_enrollment=45
    )
    db.add(section)
    db.flush()
    
    db.commit()
    
    return {
        "semester": semester,
        "course": course,
        "instructor": instructor,
        "room": room,
        "section": section,
        "program": program
    }


def test_schedule_generation_balanced(db: Session, setup_test_data):
    """Test balanced schedule generation."""
    engine = SchedulingEngine(db)
    data = setup_test_data
    
    schedules, conflicts = engine.generate_schedule(
        data["semester"].id,
        OptimizationStrategy.BALANCED
    )
    
    assert len(schedules) > 0
    assert all(s.semester_id == data["semester"].id for s in schedules)


def test_schedule_generation_compact(db: Session, setup_test_data):
    """Test compact schedule generation."""
    engine = SchedulingEngine(db)
    data = setup_test_data
    
    schedules, conflicts = engine.generate_schedule(
        data["semester"].id,
        OptimizationStrategy.COMPACT
    )
    
    assert len(schedules) > 0


def test_conflict_detection_instructor_overlap(db: Session, setup_test_data):
    """Test detection of instructor overlap conflict."""
    data = setup_test_data
    
    # Create overlapping schedules
    schedule1 = Schedule(
        code="SCHED001",
        semester_id=data["semester"].id,
        section_id=data["section"].id,
        course_id=data["course"].id,
        instructor_id=data["instructor"].id,
        room_id=data["room"].id,
        day_of_week=0,
        start_time=time(9, 0),
        end_time=time(10, 30),
        status="draft"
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
        end_time=time(11, 30),
        status="draft"
    )
    db.add(schedule2)
    db.commit()
    
    engine = SchedulingEngine(db)
    engine._detect_conflicts(schedule2)
    
    assert len(engine.conflicts) > 0
    assert any(c.conflict_type == "instructor_overlap" for c in engine.conflicts)


def test_conflict_detection_room_overlap(db: Session, setup_test_data):
    """Test detection of room overlap conflict."""
    data = setup_test_data
    
    schedule1 = Schedule(
        code="SCHED001",
        semester_id=data["semester"].id,
        section_id=data["section"].id,
        course_id=data["course"].id,
        instructor_id=data["instructor"].id,
        room_id=data["room"].id,
        day_of_week=0,
        start_time=time(9, 0),
        end_time=time(10, 30),
        status="draft"
    )
    db.add(schedule1)
    db.flush()
    
    # Create user for second instructor
    user2 = User(
        email="instructor2@test.com",
        password_hash="hashed_password",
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
    
    schedule2 = Schedule(
        code="SCHED002",
        semester_id=data["semester"].id,
        section_id=data["section"].id,
        course_id=data["course"].id,
        instructor_id=instructor2.id,
        room_id=data["room"].id,
        day_of_week=0,
        start_time=time(10, 0),
        end_time=time(11, 30),
        status="draft"
    )
    db.add(schedule2)
    db.commit()
    
    engine = SchedulingEngine(db)
    engine._detect_conflicts(schedule2)
    
    assert len(engine.conflicts) > 0
    assert any(c.conflict_type == "room_overlap" for c in engine.conflicts)


def test_conflict_resolution_suggestions(db: Session, setup_test_data):
    """Test conflict resolution suggestions."""
    from app.db.models import Conflict
    
    data = setup_test_data
    
    schedule = Schedule(
        code="SCHED001",
        semester_id=data["semester"].id,
        section_id=data["section"].id,
        course_id=data["course"].id,
        instructor_id=data["instructor"].id,
        room_id=data["room"].id,
        day_of_week=0,
        start_time=time(9, 0),
        end_time=time(10, 30),
        status="draft"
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
    
    engine = SchedulingEngine(db)
    suggestions = engine.get_conflict_resolution_suggestions(conflict)
    
    assert len(suggestions) > 0
    assert any(s["type"] == "reschedule" for s in suggestions)


def test_schedule_optimization(db: Session, setup_test_data):
    """Test schedule optimization."""
    data = setup_test_data
    
    # Create initial schedules
    schedule = Schedule(
        code="SCHED001",
        semester_id=data["semester"].id,
        section_id=data["section"].id,
        course_id=data["course"].id,
        instructor_id=data["instructor"].id,
        room_id=data["room"].id,
        day_of_week=0,
        start_time=time(9, 0),
        end_time=time(10, 30),
        status="draft"
    )
    db.add(schedule)
    db.commit()
    
    engine = SchedulingEngine(db)
    optimized, conflicts = engine.optimize_existing_schedule(
        data["semester"].id,
        OptimizationStrategy.BALANCED
    )
    
    assert len(optimized) > 0
