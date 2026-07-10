import { createSlice, PayloadAction } from '@reduxjs/toolkit'
import { Schedule } from '@types/entities'

interface ScheduleState {
  items: Schedule[]
  isLoading: boolean
  error: string | null
}

const initialState: ScheduleState = {
  items: [],
  isLoading: false,
  error: null,
}

const scheduleSlice = createSlice({
  name: 'schedules',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload
    },
    setSchedules: (state, action: PayloadAction<Schedule[]>) => {
      state.items = action.payload
      state.error = null
    },
    addSchedule: (state, action: PayloadAction<Schedule>) => {
      state.items.push(action.payload)
    },
    updateSchedule: (state, action: PayloadAction<Schedule>) => {
      const index = state.items.findIndex((s) => s.id === action.payload.id)
      if (index !== -1) {
        state.items[index] = action.payload
      }
    },
    deleteSchedule: (state, action: PayloadAction<number>) => {
      state.items = state.items.filter((s) => s.id !== action.payload)
    },
    setError: (state, action: PayloadAction<string>) => {
      state.error = action.payload
    },
  },
})

export const {
  setLoading,
  setSchedules,
  addSchedule,
  updateSchedule,
  deleteSchedule,
  setError,
} = scheduleSlice.actions
export default scheduleSlice.reducer
