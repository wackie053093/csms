"""Frontend React components for schedule display."""

import React, { useEffect, useState } from 'react'
import {
  Box,
  Card,
  CardContent,
  Grid,
  Typography,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Select,
  MenuItem,
  CircularProgress,
  Alert,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  IconButton,
  Tooltip,
} from '@mui/material'
import {
  Edit as EditIcon,
  Delete as DeleteIcon,
  Visibility as ViewIcon,
  Add as AddIcon,
  Download as DownloadIcon,
} from '@mui/icons-material'

import { useAppDispatch, useAppSelector } from '@/hooks/redux'
import { apiClient } from '@/services/api'
import type { Schedule, Semester } from '@/types'

interface ScheduleViewProps {
  semesterId?: number
}

export const ScheduleView: React.FC<ScheduleViewProps> = ({ semesterId }) => {
  const dispatch = useAppDispatch()
  const [schedules, setSchedules] = useState<Schedule[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [selectedSchedule, setSelectedSchedule] = useState<Schedule | null>(null)
  const [openDialog, setOpenDialog] = useState(false)
  const [openEditDialog, setOpenEditDialog] = useState(false)
  const [currentSemester, setCurrentSemester] = useState(semesterId)

  // Fetch schedules
  useEffect(() => {
    fetchSchedules()
  }, [currentSemester])

  const fetchSchedules = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await apiClient.get('/schedules', {
        params: { semester_id: currentSemester },
      })
      setSchedules(response.data.data || [])
    } catch (err: any) {
      setError(err.message || 'Failed to load schedules')
    } finally {
      setLoading(false)
    }
  }

  const handleAddSchedule = () => {
    setSelectedSchedule(null)
    setOpenEditDialog(true)
  }

  const handleEditSchedule = (schedule: Schedule) => {
    setSelectedSchedule(schedule)
    setOpenEditDialog(true)
  }

  const handleViewDetails = (schedule: Schedule) => {
    setSelectedSchedule(schedule)
    setOpenDialog(true)
  }

  const handleDeleteSchedule = async (id: number) => {
    if (!window.confirm('Are you sure you want to delete this schedule?')) {
      return
    }

    try {
      await apiClient.delete(`/schedules/${id}`)
      fetchSchedules()
    } catch (err: any) {
      setError(err.message || 'Failed to delete schedule')
    }
  }

  const handleSaveSchedule = async (data: Partial<Schedule>) => {
    try {
      if (selectedSchedule?.id) {
        await apiClient.put(`/schedules/${selectedSchedule.id}`, data)
      } else {
        await apiClient.post('/schedules', data)
      }
      fetchSchedules()
      setOpenEditDialog(false)
    } catch (err: any) {
      setError(err.message || 'Failed to save schedule')
    }
  }

  const getDayName = (day: number): string => {
    const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    return days[day] || ''
  }

  const getStatusColor = (status: string): 'default' | 'primary' | 'success' | 'error' | 'warning' => {
    switch (status) {
      case 'published':
        return 'success'
      case 'draft':
        return 'warning'
      case 'archived':
        return 'default'
      default:
        return 'default'
    }
  }

  return (
    <Box sx={{ width: '100%' }}>
      {/* Header */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
        <Typography variant="h4">Schedules</Typography>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={handleAddSchedule}
        >
          Add Schedule
        </Button>
      </Box>

      {/* Error Alert */}
      {error && (
        <Alert severity="error" onClose={() => setError(null)} sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      {/* Loading State */}
      {loading ? (
        <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
          <CircularProgress />
        </Box>
      ) : (
        /* Schedules Table */
        <TableContainer component={Paper}>
          <Table>
            <TableHead>
              <TableRow sx={{ backgroundColor: '#f5f5f5' }}>
                <TableCell>Course</TableCell>
                <TableCell>Section</TableCell>
                <TableCell>Instructor</TableCell>
                <TableCell>Room</TableCell>
                <TableCell>Day</TableCell>
                <TableCell>Time</TableCell>
                <TableCell>Status</TableCell>
                <TableCell align="right">Actions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {schedules.map((schedule) => (
                <TableRow key={schedule.id} hover>
                  <TableCell>{schedule.course?.code}</TableCell>
                  <TableCell>{schedule.section?.code}</TableCell>
                  <TableCell>
                    {schedule.instructor?.user?.first_name}{' '}
                    {schedule.instructor?.user?.last_name}
                  </TableCell>
                  <TableCell>{schedule.room?.code}</TableCell>
                  <TableCell>{getDayName(schedule.day_of_week)}</TableCell>
                  <TableCell>
                    {schedule.start_time} - {schedule.end_time}
                  </TableCell>
                  <TableCell>
                    <Chip
                      label={schedule.status}
                      color={getStatusColor(schedule.status)}
                      size="small"
                      variant={schedule.has_conflict ? 'outlined' : 'filled'}
                    />
                  </TableCell>
                  <TableCell align="right">
                    <Tooltip title="View Details">
                      <IconButton
                        size="small"
                        onClick={() => handleViewDetails(schedule)}
                      >
                        <ViewIcon />
                      </IconButton>
                    </Tooltip>
                    <Tooltip title="Edit">
                      <IconButton
                        size="small"
                        onClick={() => handleEditSchedule(schedule)}
                      >
                        <EditIcon />
                      </IconButton>
                    </Tooltip>
                    <Tooltip title="Delete">
                      <IconButton
                        size="small"
                        onClick={() => handleDeleteSchedule(schedule.id)}
                      >
                        <DeleteIcon />
                      </IconButton>
                    </Tooltip>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}

      {/* Details Dialog */}
      <Dialog open={openDialog} onClose={() => setOpenDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Schedule Details</DialogTitle>
        <DialogContent>
          {selectedSchedule && (
            <Box sx={{ pt: 2 }}>
              <Typography variant="body2">
                <strong>Course:</strong> {selectedSchedule.course?.title}
              </Typography>
              <Typography variant="body2">
                <strong>Instructor:</strong> {selectedSchedule.instructor?.user?.first_name}{' '}
                {selectedSchedule.instructor?.user?.last_name}
              </Typography>
              <Typography variant="body2">
                <strong>Room:</strong> {selectedSchedule.room?.name}
              </Typography>
              <Typography variant="body2">
                <strong>Time:</strong> {getDayName(selectedSchedule.day_of_week)} {selectedSchedule.start_time} -
                {selectedSchedule.end_time}
              </Typography>
              <Typography variant="body2">
                <strong>Status:</strong> {selectedSchedule.status}
              </Typography>
              {selectedSchedule.has_conflict && (
                <Alert severity="warning" sx={{ mt: 2 }}>
                  This schedule has conflicts
                </Alert>
              )}
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenDialog(false)}>Close</Button>
        </DialogActions>
      </Dialog>

      {/* Edit Dialog */}
      <ScheduleEditDialog
        open={openEditDialog}
        schedule={selectedSchedule}
        onClose={() => setOpenEditDialog(false)}
        onSave={handleSaveSchedule}
      />
    </Box>
  )
}

interface ScheduleEditDialogProps {
  open: boolean
  schedule: Schedule | null
  onClose: () => void
  onSave: (data: Partial<Schedule>) => Promise<void>
}

const ScheduleEditDialog: React.FC<ScheduleEditDialogProps> = ({
  open,
  schedule,
  onClose,
  onSave,
}) => {
  const [formData, setFormData] = useState<Partial<Schedule>>({})
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (schedule) {
      setFormData(schedule)
    } else {
      setFormData({})
    }
  }, [schedule, open])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    try {
      await onSave(formData)
    } finally {
      setLoading(false)
    }
  }

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>{schedule?.id ? 'Edit Schedule' : 'Add Schedule'}</DialogTitle>
      <form onSubmit={handleSubmit}>
        <DialogContent>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, pt: 2 }}>
            <TextField
              label="Course"
              disabled
              fullWidth
              value={formData.course?.title || ''}
            />
            <TextField
              label="Instructor"
              disabled
              fullWidth
              value={
                formData.instructor
                  ? `${formData.instructor.user?.first_name} ${formData.instructor.user?.last_name}`
                  : ''
              }
            />
            <TextField
              label="Room"
              disabled
              fullWidth
              value={formData.room?.name || ''}
            />
            <Select
              label="Day"
              value={formData.day_of_week || 0}
              onChange={(e) =>
                setFormData({ ...formData, day_of_week: e.target.value as number })
              }
            >
              <MenuItem value={0}>Monday</MenuItem>
              <MenuItem value={1}>Tuesday</MenuItem>
              <MenuItem value={2}>Wednesday</MenuItem>
              <MenuItem value={3}>Thursday</MenuItem>
              <MenuItem value={4}>Friday</MenuItem>
            </Select>
            <TextField
              label="Start Time"
              type="time"
              value={formData.start_time || ''}
              onChange={(e) => setFormData({ ...formData, start_time: e.target.value })}
              InputLabelProps={{ shrink: true }}
              fullWidth
            />
            <TextField
              label="End Time"
              type="time"
              value={formData.end_time || ''}
              onChange={(e) => setFormData({ ...formData, end_time: e.target.value })}
              InputLabelProps={{ shrink: true }}
              fullWidth
            />
            <Select
              label="Status"
              value={formData.status || 'draft'}
              onChange={(e) => setFormData({ ...formData, status: e.target.value as string })}
            >
              <MenuItem value="draft">Draft</MenuItem>
              <MenuItem value="published">Published</MenuItem>
              <MenuItem value="archived">Archived</MenuItem>
            </Select>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={onClose}>Cancel</Button>
          <Button type="submit" variant="contained" disabled={loading}>
            {loading ? <CircularProgress size={24} /> : 'Save'}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  )
}

export default ScheduleView
