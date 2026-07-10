import Dexie, { Table } from 'dexie'
import { User, Instructor, Program, Course, Section, Room, Building, TimeSlot, Semester, Schedule, Conflict } from '@types/entities'

export class CSMSDB extends Dexie {
  users!: Table<User>
  instructors!: Table<Instructor>
  programs!: Table<Program>
  courses!: Table<Course>
  sections!: Table<Section>
  rooms!: Table<Room>
  buildings!: Table<Building>
  timeSlots!: Table<TimeSlot>
  semesters!: Table<Semester>
  schedules!: Table<Schedule>
  conflicts!: Table<Conflict>

  constructor() {
    super('csmsdb')
    this.version(1).stores({
      users: '++id, email',
      instructors: '++id, user_id',
      programs: '++id, code',
      courses: '++id, code',
      sections: '++id, code',
      rooms: '++id, code',
      buildings: '++id, code',
      timeSlots: '++id',
      semesters: '++id, code',
      schedules: '++id, code',
      conflicts: '++id, schedule_id',
    })
  }
}

export const db = new CSMSDB()
