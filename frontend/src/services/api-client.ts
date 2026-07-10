import axios, { AxiosInstance, AxiosError } from 'axios'
import { store } from '@store'
import { logout } from '@store/slices/authSlice'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const API_PREFIX = import.meta.env.VITE_API_PREFIX || '/api/v1'

class ApiClient {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: `${API_URL}${API_PREFIX}`,
      timeout: import.meta.env.VITE_API_TIMEOUT || 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem(import.meta.env.VITE_JWT_STORAGE_KEY || 'csms_token')
        if (token) {
          config.headers.Authorization = `Bearer ${token}`
        }
        return config
      },
      (error) => Promise.reject(error)
    )

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        if (error.response?.status === 401) {
          store.dispatch(logout())
          window.location.href = '/login'
        }
        return Promise.reject(error)
      }
    )
  }

  get = <T,>(url: string) => this.client.get<T>(url)
  post = <T,>(url: string, data?: any) => this.client.post<T>(url, data)
  put = <T,>(url: string, data?: any) => this.client.put<T>(url, data)
  delete = <T,>(url: string) => this.client.delete<T>(url)
  patch = <T,>(url: string, data?: any) => this.client.patch<T>(url, data)
}

export default new ApiClient()
