import { createSlice, PayloadAction } from '@reduxjs/toolkit'
import { Course } from '@types/entities'

interface CourseState {
  items: Course[]
  isLoading: boolean
  error: string | null
}

const initialState: CourseState = {
  items: [],
  isLoading: false,
  error: null,
}

const courseSlice = createSlice({
  name: 'courses',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload
    },
    setCourses: (state, action: PayloadAction<Course[]>) => {
      state.items = action.payload
      state.error = null
    },
    addCourse: (state, action: PayloadAction<Course>) => {
      state.items.push(action.payload)
    },
    updateCourse: (state, action: PayloadAction<Course>) => {
      const index = state.items.findIndex((c) => c.id === action.payload.id)
      if (index !== -1) {
        state.items[index] = action.payload
      }
    },
    deleteCourse: (state, action: PayloadAction<number>) => {
      state.items = state.items.filter((c) => c.id !== action.payload)
    },
    setError: (state, action: PayloadAction<string>) => {
      state.error = action.payload
    },
  },
})

export const {
  setLoading,
  setCourses,
  addCourse,
  updateCourse,
  deleteCourse,
  setError,
} = courseSlice.actions
export default courseSlice.reducer
