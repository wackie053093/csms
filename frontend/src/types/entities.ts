export interface Instructor {
  id: number
  user_id: number
  employee_id: string
  department?: string
  specialization?: string
  qualification?: string
  bio?: string
  max_hours_per_week: number
  current_load: number
  availability_percentage: number
}

export interface Program {
  id: number
  code: string
  name: string
  description?: string
  department?: string
  duration_years: number
  credits_required: number
}

export interface Course {
  id: number
  code: string
  title: string
  description?: string
  credits: number
  hours_per_week: number
  program_id: number
  is_lab: boolean
}

export interface Section {
  id: number
  code: string
  name: string
  program_id: number
  year_level: number
  capacity: number
  current_enrollment: number
}

export interface Room {
  id: number
  code: string
  name: string
  building_id: number
  floor: number
  capacity: number
  room_type: string
  has_projector: boolean
  has_whiteboard: boolean
  has_ac: boolean
  is_lab: boolean
  lab_type?: string
}

export interface Building {
  id: number
  code: string
  name: string
  description?: string
  floors: number
  total_rooms: number
}

export interface TimeSlot {
  id: number
  start_time: string
  end_time: string
  day_of_week: number
  is_break: boolean
  break_name?: string
  is_available: boolean
}

export interface Semester {
  id: number
  code: string
  name: string
  start_date: string
  end_date: string
  school_year: string
  semester_number: number
  is_active: boolean
}

export interface Schedule {
  id: number
  code: string
  semester_id: number
  section_id: number
  course_id: number
  instructor_id: number
  room_id: number
  day_of_week: number
  start_time: string
  end_time: string
  status: 'draft' | 'published' | 'archived'
  has_conflict: boolean
}

export interface Conflict {
  id: number
  schedule_id: number
  conflict_type: string
  description?: string
  resolution_suggestion?: string
  is_resolved: boolean
}
