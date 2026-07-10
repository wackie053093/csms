import { createSlice, PayloadAction } from '@reduxjs/toolkit'
import { Room } from '@types/entities'

interface RoomState {
  items: Room[]
  isLoading: boolean
  error: string | null
}

const initialState: RoomState = {
  items: [],
  isLoading: false,
  error: null,
}

const roomSlice = createSlice({
  name: 'rooms',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload
    },
    setRooms: (state, action: PayloadAction<Room[]>) => {
      state.items = action.payload
      state.error = null
    },
    addRoom: (state, action: PayloadAction<Room>) => {
      state.items.push(action.payload)
    },
    updateRoom: (state, action: PayloadAction<Room>) => {
      const index = state.items.findIndex((r) => r.id === action.payload.id)
      if (index !== -1) {
        state.items[index] = action.payload
      }
    },
    deleteRoom: (state, action: PayloadAction<number>) => {
      state.items = state.items.filter((r) => r.id !== action.payload)
    },
    setError: (state, action: PayloadAction<string>) => {
      state.error = action.payload
    },
  },
})

export const {
  setLoading,
  setRooms,
  addRoom,
  updateRoom,
  deleteRoom,
  setError,
} = roomSlice.actions
export default roomSlice.reducer
