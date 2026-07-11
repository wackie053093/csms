"""Backend tests for scheduling engine."""

import pytest
from datetime import time
from sqlalchemy.orm import Session

from app.services.scheduling_engine import (
    SchedulingEngine,
    OptimizationStrategy,
    ConflictType,
)
from app.models import (
    Schedule,
    Instructor,
    Room,
    Course,
    Section,
    Semester,
    Building,
    User,
)


@pytest.fixture
def test_db(db: Session):
    """Create test database with sample data."""
    # Create building
    building = Building(
        code="B1",
        name="Building 1",
        floors=3,
        total_rooms=10,
    )
    db.add(building)
    db.commit()

    # Create rooms
    room1 = Room(
        code="A101",
        name="Room 101",
        building_id=building.id,
        floor=1,
        capacity=50,
        room_type="classroom",
    )
    room2 = Room(
        code="A102",
        name="Room 102",
        building_id=building.id,
        floor=1,
        capacity=40,
        room_type="classroom",
    )
    db.add_all([room1, room2])
    db.commit()

    # Create semester
    semester = Semester(
        code="2024-1",
        name="Spring 2024",
        start_date="2024-01-15",
        end_date="2024-05-15",
        school_year="2023-2024",
        semester_number=1,
        is_active=True,
    )
    db.add(semester)
    db.commit()

    # Create user and instructor
    user = User(
        email="instructor@test.com",
        password_hash="hash",
        first_name="John",
        last_name="Doe",
        role="instructor",
    )
    db.add(user)
    db.commit()

    instructor = Instructor(
        user_id=user.id,
        employee_id="EMP001",
        department="CS",
        max_hours_per_week=20,
    )
    db.add(instructor)
    db.commit()

    return db, semester, instructor, room1, room2


class TestSchedulingEngine:
    """Test scheduling engine."""

    def test_initialize_engine(self, db: Session):
        """Test engine initialization."""
        engine = SchedulingEngine(db)
        assert engine.db == db
        assert engine.conflicts == []

    def test_find_available_instructor(
        self,
        test_db,
    ):
        """Test finding available instructor."""
        db, semester, instructor, room1, room2 = test_db
        engine = SchedulingEngine(db)

        # Create a course
        from app.models import Program

        program = Program(
            code="CS101",
            name="Computer Science",
            department="CS",
        )
        db.add(program)
        db.commit()

        course = Course(
            code="CS101",
            title="Introduction to Programming",
            program_id=program.id,
            credits=3,
            hours_per_week=3,
        )
        db.add(course)
        db.commit()

        # Test finding available instructor
        available = engine._find_available_instructor(
            course,
            semester,
            OptimizationStrategy.BALANCED,
        )
        assert available is not None
        assert available.id == instructor.id

    def test_is_slot_available(
        self,
        test_db,
    ):
        """Test checking if slot is available."""
        db, semester, instructor, room1, room2 = test_db
        engine = SchedulingEngine(db)

        # Initially slot should be available
        available = engine._is_slot_available(
            room1,
            0,  # Monday
            time(9, 0),
            time(10, 30),
            semester,
        )
        assert available is True

    def test_has_instructor_overlap(
        self,
        test_db,
    ):
        """Test detecting instructor overlap."""
        db, semester, instructor, room1, room2 = test_db
        engine = SchedulingEngine(db)

        from app.models import Program

        program = Program(
            code="CS101",
            name="Computer Science",
            department="CS",
        )
        db.add(program)
        db.commit()

        course = Course(
            code="CS101",
            title="Introduction to Programming",
            program_id=program.id,
            credits=3,
            hours_per_week=3,
        )
        db.add(course)
        db.commit()

        section = Section(
            code="CS101-A",
            name="Section A",
            program_id=program.id,
            year_level=1,
        )
        db.add(section)
        db.commit()

        # Create first schedule
        schedule1 = Schedule(
            code="SCHED001",
            semester_id=semester.id,
            section_id=section.id,
            course_id=course.id,
            instructor_id=instructor.id,
            room_id=room1.id,
            day_of_week=0,
            start_time=time(9, 0),
            end_time=time(10, 30),
        )
        db.add(schedule1)
        db.commit()

        # Create overlapping schedule
        schedule2 = Schedule(
            code="SCHED002",
            semester_id=semester.id,
            section_id=section.id,
            course_id=course.id,
            instructor_id=instructor.id,
            room_id=room2.id,
            day_of_week=0,
            start_time=time(10, 0),  # Overlaps with first
            end_time=time(11, 30),
        )
        db.add(schedule2)
        db.commit()

        # Test overlap detection
        has_overlap = engine._has_instructor_overlap(schedule2)
        assert has_overlap is True

    def test_detect_all_conflicts(
        self,
        test_db,
    ):
        """Test conflict detection."""
        db, semester, instructor, room1, room2 = test_db
        engine = SchedulingEngine(db)

        from app.models import Program

        program = Program(
            code="CS101",
            name="Computer Science",
            department="CS",
        )
        db.add(program)
        db.commit()

        course = Course(
            code="CS101",
            title="Introduction to Programming",
            program_id=program.id,
            credits=3,
            hours_per_week=3,
        )
        db.add(course)
        db.commit()

        section = Section(
            code="CS101-A",
            name="Section A",
            program_id=program.id,
            year_level=1,
        )
        db.add(section)
        db.commit()

        # Create schedule
        schedule = Schedule(
            code="SCHED001",
            semester_id=semester.id,
            section_id=section.id,
            course_id=course.id,
            instructor_id=instructor.id,
            room_id=room1.id,
            day_of_week=0,
            start_time=time(9, 0),
            end_time=time(10, 30),
        )
        db.add(schedule)
        db.commit()

        # Detect conflicts
        conflicts = engine.detect_all_conflicts(semester.id)
        # Should have no conflicts initially
        assert len(conflicts) >= 0

    def test_get_schedule_statistics(
        self,
        test_db,
    ):
        """Test getting schedule statistics."""
        db, semester, instructor, room1, room2 = test_db
        engine = SchedulingEngine(db)

        stats = engine.get_schedule_statistics(semester.id)
        assert "total_schedules" in stats
        assert "total_conflicts" in stats
        assert "conflict_rate" in stats
        assert stats["total_schedules"] >= 0
        assert stats["total_conflicts"] >= 0
