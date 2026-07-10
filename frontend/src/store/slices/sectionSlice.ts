import { createSlice, PayloadAction } from '@reduxjs/toolkit'
import { Section } from '@types/entities'

interface SectionState {
  items: Section[]
  isLoading: boolean
  error: string | null
}

const initialState: SectionState = {
  items: [],
  isLoading: false,
  error: null,
}

const sectionSlice = createSlice({
  name: 'sections',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload
    },
    setSections: (state, action: PayloadAction<Section[]>) => {
      state.items = action.payload
      state.error = null
    },
    addSection: (state, action: PayloadAction<Section>) => {
      state.items.push(action.payload)
    },
    updateSection: (state, action: PayloadAction<Section>) => {
      const index = state.items.findIndex((s) => s.id === action.payload.id)
      if (index !== -1) {
        state.items[index] = action.payload
      }
    },
    deleteSection: (state, action: PayloadAction<number>) => {
      state.items = state.items.filter((s) => s.id !== action.payload)
    },
    setError: (state, action: PayloadAction<string>) => {
      state.error = action.payload
    },
  },
})

export const {
  setLoading,
  setSections,
  addSection,
  updateSection,
  deleteSection,
  setError,
} = sectionSlice.actions
export default sectionSlice.reducer
