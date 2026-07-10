import { db } from './database'
import { Schedule } from '@types/entities'

export const scheduleOfflineService = {
  saveSchedules: async (schedules: Schedule[]): Promise<void> => {
    await db.schedules.bulkPut(schedules)
  },

  getSchedules: async (): Promise<Schedule[]> => {
    return await db.schedules.toArray()
  },

  getScheduleById: async (id: number): Promise<Schedule | undefined> => {
    return await db.schedules.get(id)
  },

  saveSchedule: async (schedule: Schedule): Promise<number> => {
    return await db.schedules.put(schedule)
  },

  deleteSchedule: async (id: number): Promise<void> => {
    await db.schedules.delete(id)
  },

  updateSchedule: async (id: number, updates: Partial<Schedule>): Promise<void> => {
    await db.schedules.update(id, updates)
  },

  getSchedulesBySection: async (sectionId: number): Promise<Schedule[]> => {
    return await db.schedules.where('section_id').equals(sectionId).toArray()
  },

  getSchedulesByInstructor: async (instructorId: number): Promise<Schedule[]> => {
    return await db.schedules.where('instructor_id').equals(instructorId).toArray()
  },

  getSchedulesByRoom: async (roomId: number): Promise<Schedule[]> => {
    return await db.schedules.where('room_id').equals(roomId).toArray()
  },

  clearAll: async (): Promise<void> => {
    await db.schedules.clear()
  },
}
