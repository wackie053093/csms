export const useLocalStorage = <T>(key: string, initialValue: T) => {
  const getStoredValue = (): T => {
    try {
      const item = window.localStorage.getItem(key)
      return item ? JSON.parse(item) : initialValue
    } catch (error) {
      console.error(`Error reading from localStorage: ${key}`, error)
      return initialValue
    }
  }

  const setValue = (value: T | ((val: T) => T)) => {
    try {
      const valueToStore = value instanceof Function ? value(getStoredValue()) : value
      window.localStorage.setItem(key, JSON.stringify(valueToStore))
    } catch (error) {
      console.error(`Error writing to localStorage: ${key}`, error)
    }
  }

  return [getStoredValue(), setValue] as const
}
