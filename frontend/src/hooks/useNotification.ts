import { useCallback, useEffect } from 'react'
import { useAppDispatch } from './useAppDispatch'
import { addNotification, removeNotification } from '@store/slices/uiSlice'

export const useNotification = () => {
  const dispatch = useAppDispatch()

  const notify = useCallback(
    (message: string, type: 'success' | 'error' | 'warning' | 'info' = 'info') => {
      const id = Date.now().toString()
      dispatch(
        addNotification({
          message,
          type,
        })
      )

      setTimeout(() => {
        dispatch(removeNotification(id))
      }, 3000)
    },
    [dispatch]
  )

  return { notify }
}
