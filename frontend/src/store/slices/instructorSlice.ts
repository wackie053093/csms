import { createSlice, PayloadAction } from '@reduxjs/toolkit'
import { Instructor } from '@types/entities'

interface InstructorState {
  items: Instructor[]
  isLoading: boolean
  error: string | null
}

const initialState: InstructorState = {
  items: [],
  isLoading: false,
  error: null,
}

const instructorSlice = createSlice({
  name: 'instructors',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload
    },
    setInstructors: (state, action: PayloadAction<Instructor[]>) => {
      state.items = action.payload
      state.error = null
    },
    addInstructor: (state, action: PayloadAction<Instructor>) => {
      state.items.push(action.payload)
    },
    updateInstructor: (state, action: PayloadAction<Instructor>) => {
      const index = state.items.findIndex((i) => i.id === action.payload.id)
      if (index !== -1) {
        state.items[index] = action.payload
      }
    },
    deleteInstructor: (state, action: PayloadAction<number>) => {
      state.items = state.items.filter((i) => i.id !== action.payload)
    },
    setError: (state, action: PayloadAction<string>) => {
      state.error = action.payload
    },
  },
})

export const {
  setLoading,
  setInstructors,
  addInstructor,
  updateInstructor,
  deleteInstructor,
  setError,
} = instructorSlice.actions
export default instructorSlice.reducer
