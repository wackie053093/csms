"""React component for displaying schedule in grid format."""

import React, { useMemo } from 'react';
import {
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  Box,
  Tooltip,
} from '@mui/material';
import { useAppSelector } from '../../hooks/useAppDispatch';
import { selectSchedules } from '../../store/slices/scheduleSlice';
import type { Schedule } from '../../types/api';

interface ScheduleGridProps {
  semesterId?: number;
  filterId?: string;
  instructorId?: number;
  sectionId?: number;
}

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'];
const HOURS = Array.from({ length: 9 }, (_, i) => `${i + 8}:00`);

const ScheduleGrid: React.FC<ScheduleGridProps> = ({
  semesterId,
  filterId,
  instructorId,
  sectionId,
}) => {
  const schedules = useAppSelector(selectSchedules);

  // Filter schedules
  const filtered = useMemo(() => {
    return schedules.filter((s) => {
      if (semesterId && s.semester_id !== semesterId) return false;
      if (instructorId && s.instructor_id !== instructorId) return false;
      if (sectionId && s.section_id !== sectionId) return false;
      return true;
    });
  }, [schedules, semesterId, instructorId, sectionId]);

  // Build grid
  const grid = useMemo(() => {
    const cells: Record<string, Schedule[]> = {};
    filtered.forEach((schedule) => {
      const key = `${schedule.day_of_week}-${schedule.start_time}`;
      if (!cells[key]) cells[key] = [];
      cells[key].push(schedule);
    });
    return cells;
  }, [filtered]);

  const getStatusColor = (status: string): 'default' | 'primary' | 'success' | 'error' => {
    switch (status) {
      case 'published':
        return 'success';
      case 'draft':
        return 'default';
      case 'archived':
        return 'error';
      default:
        return 'primary';
    }
  };

  return (
    <TableContainer component={Paper}>
      <Table stickyHeader>
        <TableHead>
          <TableRow sx={{ backgroundColor: '#f5f5f5' }}>
            <TableCell sx={{ fontWeight: 'bold', width: '100px' }}>Time</TableCell>
            {DAYS.map((day) => (
              <TableCell
                key={day}
                align="center"
                sx={{ fontWeight: 'bold', width: '14%' }}
              >
                {day}
              </TableCell>
            ))}
          </TableRow>
        </TableHead>
        <TableBody>
          {HOURS.map((hour) => (
            <TableRow key={hour}>
              <TableCell sx={{ fontWeight: 'bold', backgroundColor: '#f9f9f9' }}>
                {hour}
              </TableCell>
              {DAYS.map((_, dayIndex) => {
                const cellKey = `${dayIndex}-${hour}`;
                const cellSchedules = grid[cellKey] || [];

                return (
                  <TableCell
                    key={cellKey}
                    align="center"
                    sx={{
                      verticalAlign: 'top',
                      padding: '4px',
                      backgroundColor: cellSchedules.length > 0 ? '#f0f4ff' : 'transparent',
                      borderLeft: cellSchedules.length > 0 ? '2px solid #1976d2' : 'none',
                    }}
                  >
                    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 0.5 }}>
                      {cellSchedules.map((schedule, idx) => (
                        <Tooltip
                          key={idx}
                          title={`${schedule.course?.title || 'N/A'} - Room: ${schedule.room?.code}`}
                        >
                          <Chip
                            label={schedule.course?.code || 'N/A'}
                            size="small"
                            color={getStatusColor(schedule.status)}
                            variant="outlined"
                            sx={{
                              fontSize: '0.65rem',
                              height: '20px',
                            }}
                          />
                        </Tooltip>
                      ))}
                    </Box>
                  </TableCell>
                );
              })}
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
};

export default ScheduleGrid;
