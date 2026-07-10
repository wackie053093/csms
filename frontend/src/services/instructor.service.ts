import apiClient from './api-client'
import { Instructor } from '@types/entities'

export const instructorService = {
  getAll: async (skip: number = 0, limit: number = 100): Promise<Instructor[]> => {
    const response = await apiClient.get<Instructor[]>(
      `/instructors?skip=${skip}&limit=${limit}`
    )
    return response.data
  },

  getById: async (id: number): Promise<Instructor> => {
    const response = await apiClient.get<Instructor>(`/instructors/${id}`)
    return response.data
  },

  create: async (data: Partial<Instructor>): Promise<Instructor> => {
    const response = await apiClient.post<Instructor>('/instructors', data)
    return response.data
  },

  update: async (id: number, data: Partial<Instructor>): Promise<Instructor> => {
    const response = await apiClient.put<Instructor>(`/instructors/${id}`, data)
    return response.data
  },

  delete: async (id: number): Promise<void> => {
    await apiClient.delete(`/instructors/${id}`)
  },
}
