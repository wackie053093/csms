import { createSlice, PayloadAction } from '@reduxjs/toolkit'
import { Conflict } from '@types/entities'

interface ConflictState {
  items: Conflict[]
  isLoading: boolean
  error: string | null
}

const initialState: ConflictState = {
  items: [],
  isLoading: false,
  error: null,
}

const conflictSlice = createSlice({
  name: 'conflicts',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload
    },
    setConflicts: (state, action: PayloadAction<Conflict[]>) => {
      state.items = action.payload
      state.error = null
    },
    addConflict: (state, action: PayloadAction<Conflict>) => {
      state.items.push(action.payload)
    },
    updateConflict: (state, action: PayloadAction<Conflict>) => {
      const index = state.items.findIndex((c) => c.id === action.payload.id)
      if (index !== -1) {
        state.items[index] = action.payload
      }
    },
    deleteConflict: (state, action: PayloadAction<number>) => {
      state.items = state.items.filter((c) => c.id !== action.payload)
    },
    setError: (state, action: PayloadAction<string>) => {
      state.error = action.payload
    },
  },
})

export const {
  setLoading,
  setConflicts,
  addConflict,
  updateConflict,
  deleteConflict,
  setError,
} = conflictSlice.actions
export default conflictSlice.reducer
