import { db } from './database'
import { User } from '@types/entities'

export const userOfflineService = {
  saveUsers: async (users: User[]): Promise<void> => {
    await db.users.bulkPut(users)
  },

  getUsers: async (): Promise<User[]> => {
    return await db.users.toArray()
  },

  getUserById: async (id: number): Promise<User | undefined> => {
    return await db.users.get(id)
  },

  getUserByEmail: async (email: string): Promise<User | undefined> => {
    return await db.users.where('email').equals(email).first()
  },

  saveUser: async (user: User): Promise<number> => {
    return await db.users.put(user)
  },

  deleteUser: async (id: number): Promise<void> => {
    await db.users.delete(id)
  },

  clearAll: async (): Promise<void> => {
    await db.users.clear()
  },
}
