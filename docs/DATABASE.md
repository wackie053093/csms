# CSMS Database Schema Documentation

## Overview

The CSMS database uses a normalized relational model with PostgreSQL for production and SQLite for offline support. This document outlines the complete database schema, relationships, and constraints.

## Entity Relationship Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         USERS                                   │
│ ┌────────────────────────────────────────────────────────────┐ │
│ │ id (PK)          │ email (UNIQUE)  │ password_hash        │ │
│ │ first_name       │ last_name       │ phone                │ │
│ │ role (ENUM)      │ is_active       │ is_verified          │ │
│ │ last_login       │ created_at      │ updated_at           │ │
│ └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
         │                                          │
         │ 1:1                                      │ 1:1
         ▼                                          ▼
┌─────────────────────────┐          ┌────────────────────────────┐
│    INSTRUCTORS          │          │   DEPARTMENTS              │
│ ┌─────────────────────┐ │          │ ┌──────────────────────┐   │
│ │ id (PK)             │ │          │ │ id (PK)              │   │
│ │ user_id (FK)        │ │          │ │ name                 │   │
│ │ employee_id (UNIQUE)│ │          │ │ head_id (FK -> Users)│   │
│ │ department          │ │          │ │ created_at           │   │
│ │ specialization      │ │          │ │ updated_at           │   │
│ │ qualification       │ │          │ └──────────────────────┘   │
│ │ bio                 │ │          └────────────────────────────┘
│ │ max_hours_per_week  │ │
│ │ current_load        │ │
│ │ availability_%      │ │
│ │ created_at          │ │
│ │ updated_at          │ │
│ └─────────────────────┘ │
└─────────────────────────┘
         │
         │ 1:N (teaches)
         ▼
    ┌─────────────────────────────────────────────────────────┐
    │                    SCHEDULES                            │
    │ ┌─────────────────────────────────────────────────────┐ │
    │ │ id (PK)           │ code (UNIQUE)                   │ │
    │ │ semester_id (FK)  │ section_id (FK)                 │ │
    │ │ course_id (FK)    │ instructor_id (FK)              │ │
    │ │ room_id (FK)      │ day_of_week                     │ │
    │ │ start_time        │ end_time                        │ │
    │ │ status (ENUM)     │ has_conflict                    │ │
    │ │ created_at        │ updated_at                      │ │
    │ └─────────────────────────────────────────────────────┘ │
    └─────────────────────────────────────────────────────────┘
         │
         │ 1:N
         ▼
    ┌──────────────────────────────────────────────────┐
    │              CONFLICTS                          │
    │ ┌──────────────────────────────────────────────┐ │
    │ │ id (PK)                    │ schedule_id (FK) │ │
    │ │ conflict_type (ENUM)       │ description      │ │
    │ │ resolution_suggestion      │ is_resolved      │ │
    │ │ created_at                 │ updated_at       │ │
    │ └──────────────────────────────────────────────┘ │
    └──────────────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────────────┐
│                       PROGRAMS                                  │
│ ┌────────────────────────────────────────────────────────────┐ │
│ │ id (PK)          │ code (UNIQUE)   │ name                 │ │
│ │ description      │ department      │ duration_years       │ │
│ │ credits_required │ created_at      │ updated_at           │ │
│ └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
         │
         │ 1:N
         ▼
┌─────────────────────────┐              ┌─────────────────────────┐
│       COURSES           │              │      SECTIONS           │
│ ┌─────────────────────┐ │              │ ┌─────────────────────┐ │
│ │ id (PK)             │ │              │ │ id (PK)             │ │
│ │ code (UNIQUE)       │ │              │ │ code                │ │
│ │ title               │ │              │ │ name                │ │
│ │ description         │ │              │ │ program_id (FK)     │ │
│ │ credits             │ │              │ │ year_level          │ │
│ │ hours_per_week      │ │              │ │ capacity            │ │
│ │ program_id (FK)     │ │              │ │ current_enrollment  │ │
│ │ is_lab              │ │              │ │ created_at          │ │
│ │ created_at          │ │              │ │ updated_at          │ │
│ │ updated_at          │ │              │ └─────────────────────┘ │
│ └─────────────────────┘ │              └─────────────────────────┘
└─────────────────────────┘


┌──────────────────────────────────────────────────────────────┐
│                     BUILDINGS                               │
│ ┌────────────────────────────────────────────────────────┐  │
│ │ id (PK)         │ code (UNIQUE)   │ name               │  │
│ │ description     │ floors          │ total_rooms        │  │
│ │ created_at      │ updated_at                           │  │
│ └────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
         │
         │ 1:N
         ▼
    ┌─────────────────────────────────────┐
    │           ROOMS                     │
    │ ┌─────────────────────────────────┐ │
    │ │ id (PK)          │ code (UNIQUE)│ │
    │ │ name             │ building_id  │ │
    │ │ floor            │ capacity     │ │
    │ │ room_type        │ has_projector│ │
    │ │ has_whiteboard   │ has_ac       │ │
    │ │ is_lab           │ lab_type     │ │
    │ │ created_at       │ updated_at   │ │
    │ └─────────────────────────────────┘ │
    └─────────────────────────────────────┘


┌──────────────────────────────────────────────────────────────┐
│                  TIME_SLOTS                                 │
│ ┌────────────────────────────────────────────────────────┐  │
│ │ id (PK)         │ start_time      │ end_time           │  │
│ │ day_of_week     │ is_break        │ break_name         │  │
│ │ is_available    │ created_at      │ updated_at         │  │
│ └────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘


┌──────────────────────────────────────────────────────────────┐
│                   SEMESTERS                                 │
│ ┌────────────────────────────────────────────────────────┐  │
│ │ id (PK)         │ code (UNIQUE)   │ name               │  │
│ │ start_date      │ end_date        │ school_year        │  │
│ │ semester_number │ is_active       │ created_at         │  │
│ │ updated_at                                            │  │
│ └────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

## Table Specifications

### Users

**Purpose:** Store user authentication and profile information

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    phone VARCHAR(20),
    role ENUM('admin', 'instructor', 'staff', 'student', 'guest') DEFAULT 'guest',
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    last_login TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_role (role)
);
```

**Fields:**
- `id`: Auto-incrementing primary key
- `email`: Unique email address for login
- `password_hash`: Bcrypt hashed password
- `role`: User role with permissions
- `is_active`: Soft delete flag
- `is_verified`: Email verification status
- `last_login`: Track user login activity

### Instructors

**Purpose:** Store instructor-specific information

```sql
CREATE TABLE instructors (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE,
    employee_id VARCHAR(50) UNIQUE NOT NULL,
    department VARCHAR(100),
    specialization VARCHAR(255),
    qualification VARCHAR(255),
    bio TEXT,
    max_hours_per_week INTEGER DEFAULT 20,
    current_load INTEGER DEFAULT 0,
    availability_percentage FLOAT DEFAULT 100.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    INDEX idx_employee_id (employee_id)
);
```

### Programs

**Purpose:** Store academic programs

```sql
CREATE TABLE programs (
    id SERIAL PRIMARY KEY,
    code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    department VARCHAR(100),
    duration_years INTEGER DEFAULT 4,
    credits_required INTEGER DEFAULT 120,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_code (code)
);
```

### Courses

**Purpose:** Store course definitions

```sql
CREATE TABLE courses (
    id SERIAL PRIMARY KEY,
    code VARCHAR(50) UNIQUE NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    credits INTEGER DEFAULT 3,
    hours_per_week INTEGER DEFAULT 3,
    program_id INTEGER NOT NULL,
    is_lab BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (program_id) REFERENCES programs(id),
    INDEX idx_code (code),
    INDEX idx_program_id (program_id)
);
```

### Sections

**Purpose:** Store student sections/groups

```sql
CREATE TABLE sections (
    id SERIAL PRIMARY KEY,
    code VARCHAR(50) NOT NULL,
    name VARCHAR(255) NOT NULL,
    program_id INTEGER NOT NULL,
    year_level INTEGER NOT NULL,
    capacity INTEGER DEFAULT 50,
    current_enrollment INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (program_id) REFERENCES programs(id),
    INDEX idx_code (code),
    INDEX idx_program_id (program_id)
);
```

### Buildings

**Purpose:** Store building information

```sql
CREATE TABLE buildings (
    id SERIAL PRIMARY KEY,
    code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    floors INTEGER DEFAULT 1,
    total_rooms INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_code (code)
);
```

### Rooms

**Purpose:** Store classroom and lab information

```sql
CREATE TABLE rooms (
    id SERIAL PRIMARY KEY,
    code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    building_id INTEGER NOT NULL,
    floor INTEGER DEFAULT 1,
    capacity INTEGER DEFAULT 50,
    room_type VARCHAR(50) DEFAULT 'classroom',
    has_projector BOOLEAN DEFAULT TRUE,
    has_whiteboard BOOLEAN DEFAULT TRUE,
    has_ac BOOLEAN DEFAULT TRUE,
    is_lab BOOLEAN DEFAULT FALSE,
    lab_type VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (building_id) REFERENCES buildings(id),
    INDEX idx_code (code),
    INDEX idx_building_id (building_id)
);
```

### TimeSlots

**Purpose:** Define available time slots for scheduling

```sql
CREATE TABLE time_slots (
    id SERIAL PRIMARY KEY,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    day_of_week INTEGER NOT NULL,
    is_break BOOLEAN DEFAULT FALSE,
    break_name VARCHAR(100),
    is_available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_day_of_week (day_of_week)
);
```

### Semesters

**Purpose:** Store semester information

```sql
CREATE TABLE semesters (
    id SERIAL PRIMARY KEY,
    code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    school_year VARCHAR(50) NOT NULL,
    semester_number INTEGER NOT NULL,
    is_active BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_code (code),
    INDEX idx_is_active (is_active)
);
```

### Schedules

**Purpose:** Store class schedules

```sql
CREATE TABLE schedules (
    id SERIAL PRIMARY KEY,
    code VARCHAR(50) UNIQUE NOT NULL,
    semester_id INTEGER NOT NULL,
    section_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    instructor_id INTEGER NOT NULL,
    room_id INTEGER NOT NULL,
    day_of_week INTEGER NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    status ENUM('draft', 'published', 'archived') DEFAULT 'draft',
    has_conflict BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (semester_id) REFERENCES semesters(id),
    FOREIGN KEY (section_id) REFERENCES sections(id),
    FOREIGN KEY (course_id) REFERENCES courses(id),
    FOREIGN KEY (instructor_id) REFERENCES instructors(id),
    FOREIGN KEY (room_id) REFERENCES rooms(id),
    INDEX idx_code (code),
    INDEX idx_semester_id (semester_id),
    INDEX idx_section_id (section_id),
    INDEX idx_instructor_id (instructor_id),
    INDEX idx_room_id (room_id),
    INDEX idx_status (status)
);
```

### Conflicts

**Purpose:** Store detected schedule conflicts

```sql
CREATE TABLE conflicts (
    id SERIAL PRIMARY KEY,
    schedule_id INTEGER NOT NULL,
    conflict_type ENUM(
        'instructor_overlap',
        'room_overlap',
        'section_overlap',
        'instructor_overload',
        'room_capacity',
        'other'
    ) NOT NULL,
    description TEXT,
    resolution_suggestion TEXT,
    is_resolved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (schedule_id) REFERENCES schedules(id),
    INDEX idx_schedule_id (schedule_id),
    INDEX idx_conflict_type (conflict_type),
    INDEX idx_is_resolved (is_resolved)
);
```

## Key Relationships

### 1:1 Relationships
- **Users ↔ Instructors**: One user can be one instructor

### 1:N Relationships
- **Programs → Courses**: One program has many courses
- **Programs → Sections**: One program has many sections
- **Buildings → Rooms**: One building has many rooms
- **Semesters → Schedules**: One semester has many schedules
- **Sections → Schedules**: One section has many schedule slots
- **Courses → Schedules**: One course has many schedules
- **Instructors → Schedules**: One instructor teaches many schedules
- **Rooms → Schedules**: One room hosts many schedules
- **Schedules → Conflicts**: One schedule can have many conflicts

## Indexes

Indexes are created on:
- Primary keys (automatic)
- Foreign keys for join performance
- Frequently searched columns (email, code, status)
- Date/time columns for range queries

## Data Types

- **Integers**: IDs, counts, year levels
- **VARCHAR/STRING**: Names, codes, descriptions
- **TEXT**: Bio, descriptions, suggestions
- **DATE/TIME**: Dates, timestamps
- **BOOLEAN**: Flags (is_active, is_verified)
- **ENUM**: Fixed set of values (role, status)
- **FLOAT**: Percentages

## Constraints

- **Primary Keys**: All tables have auto-incrementing PKs
- **Foreign Keys**: Maintain referential integrity
- **Unique**: email, code fields prevent duplicates
- **Not Null**: Critical fields marked as required
- **Default Values**: Timestamps, status defaults
- **Check Constraints**: Capacity > 0, availability percentage

## Migration Strategy

Use Alembic for database migrations:

```bash
# Create migration
alembic revision --autogenerate -m "Add new table"

# Apply migration
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Backup & Recovery

PostgreSQL backup:

```bash
# Full backup
pg_dump -U csms csms > backup.sql

# Restore
psql -U csms csms < backup.sql
```
