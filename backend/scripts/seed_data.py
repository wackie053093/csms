"""Seed database with sample data for development and testing."""

import asyncio
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import logging

logger = logging.getLogger(__name__)


async def seed_users(session: AsyncSession) -> dict:
    """Seed users with different roles."""
    from app.models.user import User
    from app.core.security import get_password_hash

    users = [
        User(
            email="admin@csms.local",
            password_hash=get_password_hash("admin123"),
            first_name="Admin",
            last_name="User",
            phone="+1-XXX-XXX-0001",
            role="admin",
            is_active=True,
            is_verified=True,
        ),
        User(
            email="instructor1@csms.local",
            password_hash=get_password_hash("instructor123"),
            first_name="John",
            last_name="Smith",
            phone="+1-XXX-XXX-0002",
            role="instructor",
            is_active=True,
            is_verified=True,
        ),
        User(
            email="instructor2@csms.local",
            password_hash=get_password_hash("instructor123"),
            first_name="Jane",
            last_name="Doe",
            phone="+1-XXX-XXX-0003",
            role="instructor",
            is_active=True,
            is_verified=True,
        ),
        User(
            email="staff@csms.local",
            password_hash=get_password_hash("staff123"),
            first_name="Bob",
            last_name="Johnson",
            phone="+1-XXX-XXX-0004",
            role="staff",
            is_active=True,
            is_verified=True,
        ),
    ]

    session.add_all(users)
    await session.commit()
    logger.info(f"Seeded {len(users)} users")
    return {u.email: u for u in users}


async def seed_instructors(session: AsyncSession, users: dict):
    """Seed instructor profiles."""
    from app.models.instructor import Instructor

    instructor_users = [
        ("instructor1@csms.local", "EMP001", "Computer Science"),
        ("instructor2@csms.local", "EMP002", "Mathematics"),
    ]

    instructors = []
    for email, emp_id, dept in instructor_users:
        user = users[email]
        instructor = Instructor(
            user_id=user.id,
            employee_id=emp_id,
            department=dept,
            specialization="Software Engineering" if dept == "Computer Science" else "Calculus",
            qualification="Ph.D.",
            bio="Experienced instructor with 10+ years of teaching",
            max_hours_per_week=20,
            current_load=0,
            availability_percentage=100.0,
        )
        instructors.append(instructor)

    session.add_all(instructors)
    await session.commit()
    logger.info(f"Seeded {len(instructors)} instructors")
    return instructors


async def seed_departments(session: AsyncSession):
    """Seed departments."""
    from app.models.department import Department

    departments = [
        Department(
            name="Computer Science",
        ),
        Department(
            name="Mathematics",
        ),
        Department(
            name="Engineering",
        ),
    ]

    session.add_all(departments)
    await session.commit()
    logger.info(f"Seeded {len(departments)} departments")
    return departments


async def seed_programs(session: AsyncSession):
    """Seed academic programs."""
    from app.models.program import Program

    programs = [
        Program(
            code="CS101",
            name="Bachelor of Computer Science",
            description="4-year computer science degree",
            department="Computer Science",
            duration_years=4,
            credits_required=120,
        ),
        Program(
            code="MATH101",
            name="Bachelor of Mathematics",
            description="4-year mathematics degree",
            department="Mathematics",
            duration_years=4,
            credits_required=120,
        ),
    ]

    session.add_all(programs)
    await session.commit()
    logger.info(f"Seeded {len(programs)} programs")
    return programs


async def seed_courses(session: AsyncSession, programs: list):
    """Seed courses."""
    from app.models.course import Course

    courses = [
        Course(
            code="CS101",
            title="Introduction to Programming",
            description="Fundamentals of programming concepts",
            credits=3,
            hours_per_week=3,
            program_id=programs[0].id,
            is_lab=False,
        ),
        Course(
            code="CS102",
            title="Data Structures",
            description="Advanced data structures and algorithms",
            credits=4,
            hours_per_week=4,
            program_id=programs[0].id,
            is_lab=False,
        ),
        Course(
            code="CS103",
            title="Programming Lab",
            description="Practical programming exercises",
            credits=2,
            hours_per_week=3,
            program_id=programs[0].id,
            is_lab=True,
        ),
        Course(
            code="MATH101",
            title="Calculus I",
            description="Introduction to calculus",
            credits=4,
            hours_per_week=4,
            program_id=programs[1].id,
            is_lab=False,
        ),
    ]

    session.add_all(courses)
    await session.commit()
    logger.info(f"Seeded {len(courses)} courses")
    return courses


async def seed_sections(session: AsyncSession, programs: list):
    """Seed student sections."""
    from app.models.section import Section

    sections = [
        Section(
            code="CS101-A",
            name="Section A",
            program_id=programs[0].id,
            year_level=1,
            capacity=50,
            current_enrollment=45,
        ),
        Section(
            code="CS101-B",
            name="Section B",
            program_id=programs[0].id,
            year_level=1,
            capacity=50,
            current_enrollment=48,
        ),
        Section(
            code="MATH101-A",
            name="Section A",
            program_id=programs[1].id,
            year_level=1,
            capacity=40,
            current_enrollment=38,
        ),
    ]

    session.add_all(sections)
    await session.commit()
    logger.info(f"Seeded {len(sections)} sections")
    return sections


async def seed_buildings(session: AsyncSession):
    """Seed buildings."""
    from app.models.building import Building

    buildings = [
        Building(
            code="BLDG001",
            name="Main Building",
            description="Central academic building",
            floors=5,
            total_rooms=50,
        ),
        Building(
            code="BLDG002",
            name="Science Building",
            description="Science and engineering labs",
            floors=4,
            total_rooms=40,
        ),
    ]

    session.add_all(buildings)
    await session.commit()
    logger.info(f"Seeded {len(buildings)} buildings")
    return buildings


async def seed_rooms(session: AsyncSession, buildings: list):
    """Seed classrooms and labs."""
    from app.models.room import Room

    rooms = []
    for building in buildings:
        for floor in range(1, building.floors + 1):
            for room_num in range(1, 11):
                code = f"{building.code[4:]}{floor}{room_num:02d}"
                room = Room(
                    code=code,
                    name=f"Classroom {code}",
                    building_id=building.id,
                    floor=floor,
                    capacity=50 if room_num <= 8 else 30,
                    room_type="lab" if room_num > 8 else "classroom",
                    has_projector=True,
                    has_whiteboard=True,
                    has_ac=True,
                    is_lab=room_num > 8,
                    lab_type="Computer Lab" if room_num > 8 else None,
                )
                rooms.append(room)

    session.add_all(rooms)
    await session.commit()
    logger.info(f"Seeded {len(rooms)} rooms")
    return rooms


async def seed_semesters(session: AsyncSession):
    """Seed semesters."""
    from app.models.semester import Semester

    today = datetime.now()
    semesters = [
        Semester(
            code="2024-1",
            name="Spring 2024",
            start_date=(today - timedelta(days=60)).date(),
            end_date=(today + timedelta(days=60)).date(),
            school_year="2023-2024",
            semester_number=1,
            is_active=True,
        ),
        Semester(
            code="2024-2",
            name="Fall 2024",
            start_date=(today + timedelta(days=120)).date(),
            end_date=(today + timedelta(days=240)).date(),
            school_year="2024-2025",
            semester_number=1,
            is_active=False,
        ),
    ]

    session.add_all(semesters)
    await session.commit()
    logger.info(f"Seeded {len(semesters)} semesters")
    return semesters


async def seed_schedules(
    session: AsyncSession,
    semester: dict,
    section: dict,
    course: dict,
    instructor: dict,
    room: dict,
):
    """Seed sample schedules."""
    from app.models.schedule import Schedule
    from datetime import time

    schedules = [
        Schedule(
            code="SCHED001",
            semester_id=semester.id,
            section_id=section.id,
            course_id=course.id,
            instructor_id=instructor.id,
            room_id=room.id,
            day_of_week=0,  # Monday
            start_time=time(9, 0),
            end_time=time(10, 30),
            status="published",
            has_conflict=False,
        ),
        Schedule(
            code="SCHED002",
            semester_id=semester.id,
            section_id=section.id,
            course_id=course.id,
            instructor_id=instructor.id,
            room_id=room.id,
            day_of_week=2,  # Wednesday
            start_time=time(9, 0),
            end_time=time(10, 30),
            status="published",
            has_conflict=False,
        ),
    ]

    session.add_all(schedules)
    await session.commit()
    logger.info(f"Seeded {len(schedules)} schedules")
    return schedules


async def main():
    """Main seed function."""
    import os
    from sqlalchemy import event

    database_url = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://csms:password@localhost:5432/csms",
    )

    engine = create_async_engine(database_url, echo=False)
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    async with async_session() as session:
        try:
            # Clear existing data (optional)
            await session.execute("TRUNCATE TABLE schedules CASCADE;")
            await session.execute("TRUNCATE TABLE courses CASCADE;")
            await session.execute("TRUNCATE TABLE rooms CASCADE;")
            await session.execute("TRUNCATE TABLE buildings CASCADE;")
            await session.execute("TRUNCATE TABLE sections CASCADE;")
            await session.execute("TRUNCATE TABLE programs CASCADE;")
            await session.execute("TRUNCATE TABLE instructors CASCADE;")
            await session.execute("TRUNCATE TABLE users CASCADE;")
            await session.execute("TRUNCATE TABLE semesters CASCADE;")
            await session.commit()
            logger.info("Cleared existing data")
        except Exception as e:
            logger.warning(f"Could not clear existing data: {e}")

        # Seed in order
        users = await seed_users(session)
        await seed_departments(session)
        programs = await seed_programs(session)
        courses = await seed_courses(session, programs)
        sections = await seed_sections(session, programs)
        buildings = await seed_buildings(session)
        rooms = await seed_rooms(session, buildings)
        semesters = await seed_semesters(session)
        instructors = await seed_instructors(session, users)

        # Seed sample schedules
        if semesters and sections and courses and instructors and rooms:
            await seed_schedules(
                session,
                semesters[0],
                sections[0],
                courses[0],
                instructors[0],
                rooms[0],
            )

        logger.info("Database seeding complete!")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
