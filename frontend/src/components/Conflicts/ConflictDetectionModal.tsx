import React, { useState } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Box,
  Card,
  CardHeader,
  CardContent,
  Chip,
  List,
  ListItem,
  ListItemText,
  Alert,
  CircularProgress,
  Stack,
} from '@mui/material';
import {
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
} from '@mui/icons-material';

interface Conflict {
  id: number;
  conflict_type: string;
  description: string;
  is_resolved: boolean;
  schedule_id: number;
}

interface Resolution {
  type: string;
  description: string;
  action: string;
}

interface ConflictDetectionModalProps {
  open: boolean;
  onClose: () => void;
  conflicts: Conflict[];
  loading?: boolean;
  onResolve?: (conflictId: number, resolution: Resolution) => void;
}

const ConflictDetectionModal: React.FC<ConflictDetectionModalProps> = ({
  open,
  onClose,
  conflicts,
  loading = false,
  onResolve,
}) => {
  const [selectedConflict, setSelectedConflict] = useState<Conflict | null>(null);
  const [suggestions, setSuggestions] = useState<Resolution[]>([]);
  const [loadingSuggestions, setLoadingSuggestions] = useState(false);

  const getConflictTypeColor = (
    type: string
  ): 'default' | 'error' | 'warning' | 'info' => {
    switch (type) {
      case 'instructor_overlap':
        return 'error';
      case 'room_overlap':
        return 'error';
      case 'section_overlap':
        return 'warning';
      case 'instructor_overload':
        return 'warning';
      case 'room_capacity':
        return 'info';
      default:
        return 'default';
    }
  };

  const getConflictTypeLabel = (type: string): string => {
    switch (type) {
      case 'instructor_overlap':
        return 'Instructor Overlap';
      case 'room_overlap':
        return 'Room Overlap';
      case 'section_overlap':
        return 'Section Overlap';
      case 'instructor_overload':
        return 'Instructor Overload';
      case 'room_capacity':
        return 'Room Capacity';
      default:
        return type;
    }
  };

  const handleConflictSelect = async (conflict: Conflict) => {
    setSelectedConflict(conflict);
    setLoadingSuggestions(true);
    
    // Simulate fetching suggestions
    setTimeout(() => {
      const mockSuggestions = generateSuggestions(conflict.conflict_type);
      setSuggestions(mockSuggestions);
      setLoadingSuggestions(false);
    }, 500);
  };

  const generateSuggestions = (conflictType: string): Resolution[] => {
    switch (conflictType) {
      case 'instructor_overlap':
        return [
          {
            type: 'reschedule',
            description: 'Move to Tuesday 10:00-11:30',
            action: 'reschedule-tuesday-1000',
          },
          {
            type: 'change_instructor',
            description: 'Assign to Dr. Jane Smith',
            action: 'change-instructor-jane',
          },
        ];
      case 'room_overlap':
        return [
          {
            type: 'change_room',
            description: 'Move to Room B202',
            action: 'change-room-b202',
          },
          {
            type: 'reschedule',
            description: 'Move to Wednesday 14:00-15:30',
            action: 'reschedule-wednesday-1400',
          },
        ];
      case 'room_capacity':
        return [
          {
            type: 'change_room',
            description: 'Move to larger room (Auditorium A)',
            action: 'change-room-auditorium',
          },
          {
            type: 'split_section',
            description: 'Split into two sections',
            action: 'split-section',
          },
        ];
      default:
        return [
          {
            type: 'manual_review',
            description: 'Review and manually resolve',
            action: 'manual-review',
          },
        ];
    }
  };

  const handleApplySuggestion = (resolution: Resolution) => {
    if (selectedConflict && onResolve) {
      onResolve(selectedConflict.id, resolution);
      setSelectedConflict(null);
      setSuggestions([]);
    }
  };

  const resolvedCount = conflicts.filter(c => c.is_resolved).length;
  const unresolvedCount = conflicts.filter(c => !c.is_resolved).length;

  return (
    <Dialog open={open} onClose={onClose} maxWidth="md" fullWidth>
      <DialogTitle>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <WarningIcon color="warning" />
          Conflict Detection
        </Box>
      </DialogTitle>
      <DialogContent sx={{ pt: 2 }}>
        {loading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', p: 3 }}>
            <CircularProgress />
          </Box>
        ) : (
          <Stack spacing={2}>
            {/* Statistics */}
            <Box sx={{ display: 'flex', gap: 2 }}>
              <Card sx={{ flex: 1 }}>
                <CardContent>
                  <Box sx={{ textAlign: 'center' }}>
                    <Box sx={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#f44336' }}>
                      {conflicts.length}
                    </Box>
                    <Box sx={{ color: '#666', fontSize: '0.85rem' }}>
                      Total Conflicts
                    </Box>
                  </Box>
                </CardContent>
              </Card>
              <Card sx={{ flex: 1 }}>
                <CardContent>
                  <Box sx={{ textAlign: 'center' }}>
                    <Box sx={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#f44336' }}>
                      {unresolvedCount}
                    </Box>
                    <Box sx={{ color: '#666', fontSize: '0.85rem' }}>
                      Unresolved
                    </Box>
                  </Box>
                </CardContent>
              </Card>
              <Card sx={{ flex: 1 }}>
                <CardContent>
                  <Box sx={{ textAlign: 'center' }}>
                    <Box sx={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#4caf50' }}>
                      {resolvedCount}
                    </Box>
                    <Box sx={{ color: '#666', fontSize: '0.85rem' }}>
                      Resolved
                    </Box>
                  </Box>
                </CardContent>
              </Card>
            </Box>

            {/* Conflicts List */}
            <Card>
              <CardHeader title="Detected Conflicts" />
              <CardContent>
                <List>
                  {conflicts.map(conflict => (
                    <ListItem
                      key={conflict.id}
                      button
                      selected={selectedConflict?.id === conflict.id}
                      onClick={() => handleConflictSelect(conflict)}
                      sx={{
                        borderLeft: selectedConflict?.id === conflict.id ? '4px solid #1976d2' : 'none',
                        mb: 1,
                      }}
                    >
                      <ListItemText
                        primary={
                          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                            {conflict.is_resolved ? (
                              <CheckCircleIcon sx={{ color: '#4caf50' }} />
                            ) : (
                              <WarningIcon
                                sx={{
                                  color: getConflictTypeColor(conflict.conflict_type) === 'error' ? '#f44336' : '#ff9800',
                                }}
                              />
                            )}
                            <Chip
                              label={getConflictTypeLabel(conflict.conflict_type)}
                              color={getConflictTypeColor(conflict.conflict_type)}
                              size="small"
                              variant="outlined"
                            />
                            {conflict.is_resolved && (
                              <Chip
                                label="Resolved"
                                color="success"
                                size="small"
                                variant="outlined"
                              />
                            )}
                          </Box>
                        }
                        secondary={conflict.description}
                      />
                    </ListItem>
                  ))}
                </List>
              </CardContent>
            </Card>

            {/* Suggestions */}
            {selectedConflict && (
              <Card>
                <CardHeader title="Resolution Suggestions" />
                <CardContent>
                  {loadingSuggestions ? (
                    <Box sx={{ display: 'flex', justifyContent: 'center', p: 2 }}>
                      <CircularProgress size={30} />
                    </Box>
                  ) : (
                    <List>
                      {suggestions.map((suggestion, idx) => (
                        <ListItem
                          key={idx}
                          sx={{
                            border: '1px solid #e0e0e0',
                            borderRadius: 1,
                            mb: 1,
                            p: 2,
                          }}
                        >
                          <ListItemText
                            primary={suggestion.description}
                            secondary={`Type: ${suggestion.type}`}
                          />
                          <Button
                            variant="contained"
                            color="primary"
                            size="small"
                            onClick={() => handleApplySuggestion(suggestion)}
                          >
                            Apply
                          </Button>
                        </ListItem>
                      ))}
                    </List>
                  )}
                </CardContent>
              </Card>
            )}
          </Stack>
        )}
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Close</Button>
      </DialogActions>
    </Dialog>
  );
};

export default ConflictDetectionModal;
