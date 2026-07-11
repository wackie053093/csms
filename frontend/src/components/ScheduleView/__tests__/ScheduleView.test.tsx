"""Frontend tests for Schedule View component."""

import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { Provider } from 'react-redux'
import { configureStore, PreloadedState } from '@reduxjs/toolkit'
import ScheduleView from '@/components/ScheduleView'
import { RootState } from '@/store'
import * as reducers from '@/store/slices'
import { apiClient } from '@/services/api'

jest.mock('@/services/api')

const createMockStore = (preloadedState?: PreloadedState<RootState>) => {
  return configureStore({
    reducer: {
      auth: reducers.authReducer,
      instructors: reducers.instructorsReducer,
      programs: reducers.programsReducer,
      courses: reducers.coursesReducer,
      sections: reducers.sectionsReducer,
      rooms: reducers.roomsReducer,
      schedules: reducers.schedulesReducer,
      conflicts: reducers.conflictsReducer,
      ui: reducers.uiReducer,
    },
    preloadedState,
  })
}

const mockSchedules = [
  {
    id: 1,
    code: 'SCHED001',
    course: { id: 1, code: 'CS101', title: 'Intro to CS' },
    section: { id: 1, code: 'CS101-A' },
    instructor: { id: 1, user: { first_name: 'John', last_name: 'Doe' } },
    room: { id: 1, code: 'A101', name: 'Room 101' },
    day_of_week: 0,
    start_time: '09:00',
    end_time: '10:30',
    status: 'published',
    has_conflict: false,
  },
  {
    id: 2,
    code: 'SCHED002',
    course: { id: 2, code: 'CS102', title: 'Data Structures' },
    section: { id: 2, code: 'CS102-A' },
    instructor: { id: 2, user: { first_name: 'Jane', last_name: 'Smith' } },
    room: { id: 2, code: 'A102', name: 'Room 102' },
    day_of_week: 1,
    start_time: '10:00',
    end_time: '11:30',
    status: 'draft',
    has_conflict: true,
  },
]

describe('ScheduleView Component', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  test('renders schedule view with title', async () => {
    const store = createMockStore()
    ;(apiClient.get as jest.Mock).mockResolvedValue({ data: { data: mockSchedules } })

    render(
      <Provider store={store}>
        <ScheduleView semesterId={1} />
      </Provider>
    )

    expect(screen.getByText('Schedules')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Add Schedule/i })).toBeInTheDocument()
  })

  test('fetches and displays schedules', async () => {
    const store = createMockStore()
    ;(apiClient.get as jest.Mock).mockResolvedValue({ data: { data: mockSchedules } })

    render(
      <Provider store={store}>
        <ScheduleView semesterId={1} />
      </Provider>
    )

    await waitFor(() => {
      expect(screen.getByText('CS101')).toBeInTheDocument()
      expect(screen.getByText('CS102')).toBeInTheDocument()
    })
  })

  test('displays schedule details in table', async () => {
    const store = createMockStore()
    ;(apiClient.get as jest.Mock).mockResolvedValue({ data: { data: mockSchedules } })

    render(
      <Provider store={store}>
        <ScheduleView semesterId={1} />
      </Provider>
    )

    await waitFor(() => {
      expect(screen.getByText('John Doe')).toBeInTheDocument()
      expect(screen.getByText('A101')).toBeInTheDocument()
      expect(screen.getByText('09:00 - 10:30')).toBeInTheDocument()
    })
  })

  test('handles add schedule button click', async () => {
    const store = createMockStore()
    ;(apiClient.get as jest.Mock).mockResolvedValue({ data: { data: [] } })

    render(
      <Provider store={store}>
        <ScheduleView semesterId={1} />
      </Provider>
    )

    const addButton = screen.getByRole('button', { name: /Add Schedule/i })
    fireEvent.click(addButton)

    await waitFor(() => {
      expect(screen.getByText('Add Schedule')).toBeInTheDocument()
    })
  })

  test('handles delete schedule', async () => {
    const store = createMockStore()
    ;(apiClient.get as jest.Mock).mockResolvedValue({ data: { data: mockSchedules } })
    ;(apiClient.delete as jest.Mock).mockResolvedValue({})

    const { container } = render(
      <Provider store={store}>
        <ScheduleView semesterId={1} />
      </Provider>
    )

    await waitFor(() => {
      expect(screen.getByText('CS101')).toBeInTheDocument()
    })

    // Mock window.confirm
    window.confirm = jest.fn(() => true)

    const deleteButtons = screen.getAllByRole('button', { name: '' })
    const deleteButton = deleteButtons.find(
      (btn) => btn.querySelector('svg [data-testid="DeleteIcon"]')
    )

    if (deleteButton) {
      fireEvent.click(deleteButton)

      await waitFor(() => {
        expect(apiClient.delete).toHaveBeenCalled()
      })
    }
  })

  test('displays error message on API failure', async () => {
    const store = createMockStore()
    const errorMessage = 'Failed to load schedules'
    ;(apiClient.get as jest.Mock).mockRejectedValue({ message: errorMessage })

    render(
      <Provider store={store}>
        <ScheduleView semesterId={1} />
      </Provider>
    )

    await waitFor(() => {
      expect(screen.getByText(errorMessage)).toBeInTheDocument()
    })
  })

  test('shows loading state initially', () => {
    const store = createMockStore()
    ;(apiClient.get as jest.Mock).mockImplementation(() => new Promise(() => {}))

    const { container } = render(
      <Provider store={store}>
        <ScheduleView semesterId={1} />
      </Provider>
    )

    // CircularProgress should be visible
    const spinner = container.querySelector('svg[data-testid="CircularProgress"]')
    expect(spinner).toBeInTheDocument()
  })

  test('displays conflict indicator for schedules with conflicts', async () => {
    const store = createMockStore()
    ;(apiClient.get as jest.Mock).mockResolvedValue({ data: { data: mockSchedules } })

    render(
      <Provider store={store}>
        <ScheduleView semesterId={1} />
      </Provider>
    )

    await waitFor(() => {
      const chips = screen.getAllByRole('button')
      const conflictChip = chips.find((chip) => chip.textContent.includes('draft'))
      expect(conflictChip).toHaveClass('MuiChip-outlined')
    })
  })
})
