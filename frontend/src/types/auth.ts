export interface User {
  id: number
  email: string
  first_name?: string
  last_name?: string
  phone?: string
  role: 'admin' | 'instructor' | 'staff' | 'student' | 'guest'
  is_active: boolean
  is_verified: boolean
  created_at: string
  updated_at: string
}

export interface AuthState {
  user: User | null
  accessToken: string | null
  refreshToken: string | null
  isLoading: boolean
  error: string | null
}
