import { createSlice, PayloadAction } from '@reduxjs/toolkit'
import { Program } from '@types/entities'

interface ProgramState {
  items: Program[]
  isLoading: boolean
  error: string | null
}

const initialState: ProgramState = {
  items: [],
  isLoading: false,
  error: null,
}

const programSlice = createSlice({
  name: 'programs',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload
    },
    setPrograms: (state, action: PayloadAction<Program[]>) => {
      state.items = action.payload
      state.error = null
    },
    addProgram: (state, action: PayloadAction<Program>) => {
      state.items.push(action.payload)
    },
    updateProgram: (state, action: PayloadAction<Program>) => {
      const index = state.items.findIndex((p) => p.id === action.payload.id)
      if (index !== -1) {
        state.items[index] = action.payload
      }
    },
    deleteProgram: (state, action: PayloadAction<number>) => {
      state.items = state.items.filter((p) => p.id !== action.payload)
    },
    setError: (state, action: PayloadAction<string>) => {
      state.error = action.payload
    },
  },
})

export const {
  setLoading,
  setPrograms,
  addProgram,
  updateProgram,
  deleteProgram,
  setError,
} = programSlice.actions
export default programSlice.reducer
