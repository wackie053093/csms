"""API service for scheduling operations."""

import { apiClient } from './client';
import { Schedule, Conflict } from '../types';

export interface ScheduleGenerateParams {
  semester_id: number;
  strategy: 'balanced' | 'compact' | 'instructor_preferred' | 'room_optimized';
  instructor_preferences?: Record<number, unknown>;
}

export interface ConflictResolutionParams {
  conflict_id: number;
  type: string;
  room_id?: number;
  instructor_id?: number;
  day?: number;
  start_time?: string;
  end_time?: string;
}

export const schedulingAPI = {
  /**
   * Generate schedule for a semester
   */
  generateSchedule: async (params: ScheduleGenerateParams) => {
    return apiClient.post('/schedules/generate', params);
  },

  /**
   * Get all schedules
   */
  getSchedules: async (filters?: {
    semester_id?: number;
    instructor_id?: number;
    room_id?: number;
    section_id?: number;
    skip?: number;
    limit?: number;
  }) => {
    return apiClient.get('/schedules', { params: filters });
  },

  /**
   * Get schedule by ID
   */
  getSchedule: async (id: number) => {
    return apiClient.get(`/schedules/${id}`);
  },

  /**
   * Create new schedule
   */
  createSchedule: async (data: Partial<Schedule>) => {
    return apiClient.post('/schedules', data);
  },

  /**
   * Update schedule
   */
  updateSchedule: async (id: number, data: Partial<Schedule>) => {
    return apiClient.put(`/schedules/${id}`, data);
  },

  /**
   * Delete schedule
   */
  deleteSchedule: async (id: number) => {
    return apiClient.delete(`/schedules/${id}`);
  },

  /**
   * Detect conflicts in schedule
   */
  detectConflicts: async (semesterId: number) => {
    return apiClient.post(`/conflicts/detect`, { semester_id: semesterId });
  },

  /**
   * Get all conflicts
   */
  getConflicts: async (filters?: {
    semester_id?: number;
    is_resolved?: boolean;
    skip?: number;
    limit?: number;
  }) => {
    return apiClient.get('/conflicts', { params: filters });
  },

  /**
   * Get conflict by ID
   */
  getConflict: async (id: number) => {
    return apiClient.get(`/conflicts/${id}`);
  },

  /**
   * Get resolution suggestions for conflict
   */
  getResolutionSuggestions: async (conflictId: number) => {
    return apiClient.get(`/conflicts/${conflictId}/suggestions`);
  },

  /**
   * Resolve conflict
   */
  resolveConflict: async (conflictId: number, resolution: ConflictResolutionParams) => {
    return apiClient.post(`/conflicts/${conflictId}/resolve`, resolution);
  },

  /**
   * Get conflict statistics
   */
  getConflictStats: async (semesterId: number) => {
    return apiClient.get(`/conflicts/statistics`, { params: { semester_id: semesterId } });
  },

  /**
   * Optimize existing schedule
   */
  optimizeSchedule: async (semesterId: number, strategy: string) => {
    return apiClient.post(`/schedules/${semesterId}/optimize`, { strategy });
  },

  /**
   * Get schedule conflicts for visualization
   */
  getScheduleConflicts: async (scheduleId: number) => {
    return apiClient.get(`/schedules/${scheduleId}/conflicts`);
  },

  /**
   * Get instructor teaching load
   */
  getInstructorLoad: async (instructorId: number, semesterId?: number) => {
    return apiClient.get(`/instructors/${instructorId}/load`, {
      params: { semester_id: semesterId },
    });
  },

  /**
   * Get room utilization
   */
  getRoomUtilization: async (roomId: number, semesterId?: number) => {
    return apiClient.get(`/rooms/${roomId}/utilization`, {
      params: { semester_id: semesterId },
    });
  },

  /**
   * Publish schedule
   */
  publishSchedule: async (semesterId: number) => {
    return apiClient.post(`/schedules/${semesterId}/publish`, {});
  },

  /**
   * Archive schedule
   */
  archiveSchedule: async (semesterId: number) => {
    return apiClient.post(`/schedules/${semesterId}/archive`, {});
  },
};
