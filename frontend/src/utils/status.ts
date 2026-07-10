export const getColorByStatus = (status: string): string => {
  const colors: Record<string, string> = {
    draft: '#FFA500',
    published: '#4CAF50',
    archived: '#9E9E9E',
    active: '#2196F3',
    inactive: '#BDBDBD',
  }
  return colors[status] || '#757575'
}

export const getStatusLabel = (status: string): string => {
  return status.charAt(0).toUpperCase() + status.slice(1).toLowerCase()
}
