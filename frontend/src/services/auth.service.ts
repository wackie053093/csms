import apiClient from './api-client'
import { User } from '@types/auth'

interface LoginResponse {
  access_token: string
  refresh_token: string
  token_type: string
}

interface RegisterData {
  email: string
  password: string
  first_name?: string
  last_name?: string
  phone?: string
}

export const authService = {
  login: async (email: string, password: string): Promise<LoginResponse> => {
    const response = await apiClient.post<LoginResponse>('/auth/login', {
      email,
      password,
    })
    return response.data
  },

  register: async (data: RegisterData): Promise<User> => {
    const response = await apiClient.post<User>('/auth/register', data)
    return response.data
  },

  logout: async (): Promise<void> => {
    localStorage.removeItem(import.meta.env.VITE_JWT_STORAGE_KEY || 'csms_token')
    localStorage.removeItem('refresh_token')
  },

  getCurrentUser: async (): Promise<User> => {
    const response = await apiClient.get<User>('/users/me')
    return response.data
  },
}
