import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardHeader,
  CardContent,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Chip,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  MenuItem,
  CircularProgress,
  Alert,
  Stack,
} from '@mui/material';
import {
  Edit as EditIcon,
  Delete as DeleteIcon,
  Add as AddIcon,
  Refresh as RefreshIcon,
} from '@mui/icons-material';
import { useAppDispatch, useAppSelector } from '../../hooks/useRedux';
import { fetchSchedules, createSchedule, updateSchedule, deleteSchedule } from '../../store/slices/schedulesSlice';

interface Schedule {
  id: number;
  code: string;
  course: {
    id: number;
    title: string;
    code: string;
  };
  instructor: {
    id: number;
    user: {
      first_name: string;
      last_name: string;
    };
  };
  room: {
    id: number;
    name: string;
    code: string;
  };
  section: {
    id: number;
    name: string;
  };
  day_of_week: number;
  start_time: string;
  end_time: string;
  status: 'draft' | 'published' | 'archived';
  has_conflict: boolean;
}

const ScheduleCalendar: React.FC = () => {
  const dispatch = useAppDispatch();
  const { schedules, loading, error } = useAppSelector(state => state.schedules);
  const [openDialog, setOpenDialog] = useState(false);
  const [selectedSchedule, setSelectedSchedule] = useState<Schedule | null>(null);
  const [semesterId, setSemesterId] = useState<number>(1);
  const [refreshing, setRefreshing] = useState(false);

  const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'];
  const timeSlots = generateTimeSlots();

  function generateTimeSlots() {
    const slots = [];
    for (let i = 8; i < 18; i++) {
      slots.push(`${i}:00`, `${i}:30`);
    }
    return slots;
  }

  useEffect(() => {
    dispatch(fetchSchedules({ semesterId, skip: 0, limit: 100 }));
  }, [dispatch, semesterId]);

  const handleRefresh = async () => {
    setRefreshing(true);
    await dispatch(fetchSchedules({ semesterId, skip: 0, limit: 100 }));
    setRefreshing(false);
  };

  const handleAddSchedule = () => {
    setSelectedSchedule(null);
    setOpenDialog(true);
  };

  const handleEditSchedule = (schedule: Schedule) => {
    setSelectedSchedule(schedule);
    setOpenDialog(true);
  };

  const handleDeleteSchedule = async (id: number) => {
    if (window.confirm('Are you sure you want to delete this schedule?')) {
      await dispatch(deleteSchedule(id));
    }
  };

  const handleSaveSchedule = async (formData: any) => {
    if (selectedSchedule) {
      await dispatch(updateSchedule({
        id: selectedSchedule.id,
        data: formData,
      }));
    } else {
      await dispatch(createSchedule(formData));
    }
    setOpenDialog(false);
  };

  const getScheduleForSlot = (
    dayOfWeek: number,
    timeSlot: string
  ): Schedule | undefined => {
    return schedules.find(
      s => s.day_of_week === dayOfWeek && s.start_time === timeSlot
    );
  };

  const getStatusColor = (status: string): 'default' | 'primary' | 'secondary' | 'error' | 'info' | 'success' | 'warning' => {
    switch (status) {
      case 'draft':
        return 'default';
      case 'published':
        return 'success';
      case 'archived':
        return 'error';
      default:
        return 'default';
    }
  };

  if (loading && schedules.length === 0) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight={400}>
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box sx={{ p: 2 }}>
      <Card>
        <CardHeader
          title="Schedule Calendar"
          action={
            <Stack direction="row" spacing={1}>
              <Button
                startIcon={<AddIcon />}
                variant="contained"
                color="primary"
                onClick={handleAddSchedule}
              >
                Add Schedule
              </Button>
              <Button
                startIcon={<RefreshIcon />}
                onClick={handleRefresh}
                disabled={refreshing}
              >
                Refresh
              </Button>
            </Stack>
          }
        />
        <CardContent>
          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}

          <Box sx={{ overflowX: 'auto' }}>
            <Table size="small">
              <TableHead>
                <TableRow sx={{ backgroundColor: '#f5f5f5' }}>
                  <TableCell sx={{ fontWeight: 'bold', minWidth: 80 }}>Time</TableCell>
                  {days.map((day, idx) => (
                    <TableCell key={idx} sx={{ fontWeight: 'bold', minWidth: 150 }}>
                      {day}
                    </TableCell>
                  ))}
                </TableRow>
              </TableHead>
              <TableBody>
                {timeSlots.map((slot, slotIdx) => (
                  <TableRow key={slotIdx}>
                    <TableCell sx={{ fontSize: '0.85rem', minWidth: 80 }}>
                      {slot}
                    </TableCell>
                    {days.map((_, dayIdx) => {
                      const schedule = getScheduleForSlot(dayIdx, slot);
                      return (
                        <TableCell
                          key={dayIdx}
                          sx={{
                            backgroundColor: schedule
                              ? schedule.has_conflict
                                ? '#ffebee'
                                : '#f0f7ff'
                              : 'inherit',
                            padding: 1,
                            minWidth: 150,
                            cursor: schedule ? 'pointer' : 'default',
                            '&:hover': schedule ? { backgroundColor: '#e3f2fd' } : {},
                          }}
                        >
                          {schedule && (
                            <Box
                              sx={{
                                p: 1,
                                backgroundColor: '#fff',
                                borderRadius: 1,
                                border: schedule.has_conflict ? '2px solid #f44336' : '1px solid #e0e0e0',
                              }}
                            >
                              <Box sx={{ fontSize: '0.75rem', fontWeight: 'bold' }}>
                                {schedule.course.code}
                              </Box>
                              <Box sx={{ fontSize: '0.7rem', color: '#666' }}>
                                {schedule.instructor.user.first_name}
                              </Box>
                              <Box sx={{ fontSize: '0.7rem', color: '#666' }}>
                                {schedule.room.name}
                              </Box>
                              <Chip
                                label={schedule.status}
                                size="small"
                                color={getStatusColor(schedule.status)}
                                variant="outlined"
                                sx={{ mt: 0.5, height: 20 }}
                              />
                              {schedule.has_conflict && (
                                <Chip
                                  label="Conflict"
                                  size="small"
                                  color="error"
                                  sx={{ mt: 0.5, ml: 0.5, height: 20 }}
                                />
                              )}
                              <Stack direction="row" spacing={0.5} sx={{ mt: 0.5 }}>
                                <Button
                                  size="small"
                                  startIcon={<EditIcon />}
                                  onClick={() => handleEditSchedule(schedule)}
                                  sx={{ p: 0.25 }}
                                >
                                  Edit
                                </Button>
                                <Button
                                  size="small"
                                  startIcon={<DeleteIcon />}
                                  color="error"
                                  onClick={() => handleDeleteSchedule(schedule.id)}
                                  sx={{ p: 0.25 }}
                                >
                                  Delete
                                </Button>
                              </Stack>
                            </Box>
                          )}
                        </TableCell>
                      );
                    })}
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </Box>
        </CardContent>
      </Card>

      <ScheduleDialog
        open={openDialog}
        onClose={() => setOpenDialog(false)}
        onSave={handleSaveSchedule}
        schedule={selectedSchedule}
      />
    </Box>
  );
};

interface ScheduleDialogProps {
  open: boolean;
  onClose: () => void;
  onSave: (data: any) => void;
  schedule: Schedule | null;
}

const ScheduleDialog: React.FC<ScheduleDialogProps> = ({
  open,
  onClose,
  onSave,
  schedule,
}) => {
  const [formData, setFormData] = useState<any>({
    course_id: '',
    instructor_id: '',
    room_id: '',
    section_id: '',
    day_of_week: 0,
    start_time: '09:00',
    end_time: '10:30',
    status: 'draft',
  });

  useEffect(() => {
    if (schedule) {
      setFormData({
        course_id: schedule.course.id,
        instructor_id: schedule.instructor.id,
        room_id: schedule.room.id,
        section_id: schedule.section.id,
        day_of_week: schedule.day_of_week,
        start_time: schedule.start_time,
        end_time: schedule.end_time,
        status: schedule.status,
      });
    }
  }, [schedule]);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: name === 'day_of_week' ? parseInt(value) : value,
    }));
  };

  const handleSave = () => {
    onSave(formData);
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>
        {schedule ? 'Edit Schedule' : 'Add New Schedule'}
      </DialogTitle>
      <DialogContent sx={{ pt: 2 }}>
        <Stack spacing={2}>
          <TextField
            label="Course"
            name="course_id"
            type="number"
            value={formData.course_id}
            onChange={handleChange}
            fullWidth
          />
          <TextField
            label="Instructor"
            name="instructor_id"
            type="number"
            value={formData.instructor_id}
            onChange={handleChange}
            fullWidth
          />
          <TextField
            label="Room"
            name="room_id"
            type="number"
            value={formData.room_id}
            onChange={handleChange}
            fullWidth
          />
          <TextField
            label="Section"
            name="section_id"
            type="number"
            value={formData.section_id}
            onChange={handleChange}
            fullWidth
          />
          <TextField
            label="Day of Week"
            name="day_of_week"
            select
            value={formData.day_of_week}
            onChange={handleChange}
            fullWidth
          >
            {['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'].map((day, idx) => (
              <MenuItem key={idx} value={idx}>
                {day}
              </MenuItem>
            ))}
          </TextField>
          <TextField
            label="Start Time"
            name="start_time"
            type="time"
            value={formData.start_time}
            onChange={handleChange}
            fullWidth
            inputProps={{ step: '1800' }}
          />
          <TextField
            label="End Time"
            name="end_time"
            type="time"
            value={formData.end_time}
            onChange={handleChange}
            fullWidth
            inputProps={{ step: '1800' }}
          />
          <TextField
            label="Status"
            name="status"
            select
            value={formData.status}
            onChange={handleChange}
            fullWidth
          >
            <MenuItem value="draft">Draft</MenuItem>
            <MenuItem value="published">Published</MenuItem>
            <MenuItem value="archived">Archived</MenuItem>
          </TextField>
        </Stack>
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancel</Button>
        <Button onClick={handleSave} variant="contained" color="primary">
          Save
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default ScheduleCalendar;
