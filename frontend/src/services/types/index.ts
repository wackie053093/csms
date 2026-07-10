/**
 * Type definitions for scheduling service
 */

export interface Schedule {
  id: number;
  code: string;
  semester_id: number;
  section_id: number;
  course_id: number;
  instructor_id: number;
  room_id: number;
  day_of_week: number;
  start_time: string;
  end_time: string;
  status: 'draft' | 'published' | 'archived';
  has_conflict: boolean;
  created_at: string;
  updated_at: string;
}

export interface Conflict {
  id: number;
  schedule_id: number;
  conflict_type: string;
  description: string;
  resolution_suggestion?: string;
  is_resolved: boolean;
  created_at: string;
  updated_at: string;
}

export interface ConflictStats {
  total: number;
  resolved: number;
  unresolved: number;
  by_type: Record<string, number>;
}

export interface ScheduleGenerationResult {
  schedules: Schedule[];
  conflicts: Conflict[];
}

export interface ResolutionSuggestion {
  type: string;
  description: string;
  action: string;
  parameters?: Record<string, unknown>;
}
