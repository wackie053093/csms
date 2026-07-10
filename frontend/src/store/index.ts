import { configureStore } from '@reduxjs/toolkit'
import authReducer from './slices/authSlice'
import instructorReducer from './slices/instructorSlice'
import programReducer from './slices/programSlice'
import courseReducer from './slices/courseSlice'
import sectionReducer from './slices/sectionSlice'
import roomReducer from './slices/roomSlice'
import scheduleReducer from './slices/scheduleSlice'
import conflictReducer from './slices/conflictSlice'
import uiReducer from './slices/uiSlice'

export const store = configureStore({
  reducer: {
    auth: authReducer,
    instructors: instructorReducer,
    programs: programReducer,
    courses: courseReducer,
    sections: sectionReducer,
    rooms: roomReducer,
    schedules: scheduleReducer,
    conflicts: conflictReducer,
    ui: uiReducer,
  },
})

export type RootState = ReturnType<typeof store.getState>
export type AppDispatch = typeof store.dispatch
