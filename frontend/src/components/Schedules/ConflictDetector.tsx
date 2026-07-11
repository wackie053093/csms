"""React component for detecting and displaying scheduling conflicts."""

import React, { useState, useEffect } from 'react';
import {
  Card,
  CardContent,
  CardHeader,
  Alert,
  AlertTitle,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  List,
  ListItem,
  ListItemText,
  Chip,
  Box,
  CircularProgress,
  Tooltip,
} from '@mui/material';
import {
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
} from '@mui/icons-material';
import { useAppDispatch, useAppSelector } from '../../hooks/useAppDispatch';
import { selectConflicts, setConflicts } from '../../store/slices/conflictSlice';
import { apiClient } from '../../services/api';
import type { Conflict } from '../../types/api';

interface ConflictDetectorProps {
  semesterId?: number;
  onConflictDetected?: (conflicts: Conflict[]) => void;
}

const ConflictDetector: React.FC<ConflictDetectorProps> = ({
  semesterId,
  onConflictDetected,
}) => {
  const dispatch = useAppDispatch();
  const conflicts = useAppSelector(selectConflicts);
  const [loading, setLoading] = useState(false);
  const [selectedConflict, setSelectedConflict] = useState<Conflict | null>(null);
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [loadingSuggestions, setLoadingSuggestions] = useState(false);

  const detectConflicts = async () => {
    if (!semesterId) return;

    setLoading(true);
    try {
      const response = await apiClient.get(`/conflicts/detect`, {
        params: { semester_id: semesterId },
      });
      const detectedConflicts = response.data.data || [];
      dispatch(setConflicts(detectedConflicts));
      onConflictDetected?.(detectedConflicts);
    } catch (error) {
      console.error('Error detecting conflicts:', error);
    } finally {
      setLoading(false);
    }
  };

  const getSuggestions = async (conflictId: number) => {
    setLoadingSuggestions(true);
    try {
      const response = await apiClient.get(`/conflicts/${conflictId}/suggestions`);
      setSuggestions(response.data.data || []);
    } catch (error) {
      console.error('Error getting suggestions:', error);
    } finally {
      setLoadingSuggestions(false);
    }
  };

  const handleConflictClick = async (conflict: Conflict) => {
    setSelectedConflict(conflict);
    await getSuggestions(conflict.id);
  };

  const getSeverityIcon = (severity: number) => {
    if (severity === 5) return <ErrorIcon sx={{ color: '#d32f2f' }} />;
    if (severity >= 3) return <WarningIcon sx={{ color: '#f57c00' }} />;
    return <CheckCircleIcon sx={{ color: '#388e3c' }} />;
  };

  const getSeverityColor = (
    severity: number
  ): 'error' | 'warning' | 'info' | 'success' => {
    if (severity === 5) return 'error';
    if (severity >= 3) return 'warning';
    return 'info';
  };

  const getConflictTypeLabel = (type: string) => {
    const labels: Record<string, string> = {
      instructor_overlap: 'Instructor Overlap',
      room_overlap: 'Room Conflict',
      section_overlap: 'Section Overlap',
      instructor_overload: 'Instructor Overload',
      room_capacity: 'Capacity Issue',
      other: 'Other',
    };
    return labels[type] || type;
  };

  return (
    <Card>
      <CardHeader
        title="Conflict Detection"
        action={
          <Button
            variant="contained"
            onClick={detectConflicts}
            disabled={loading || !semesterId}
            size="small"
          >
            {loading ? 'Detecting...' : 'Detect Conflicts'}
          </Button>
        }
      />
      <CardContent>
        {loading && (
          <Box sx={{ display: 'flex', justifyContent: 'center', p: 3 }}>
            <CircularProgress />
          </Box>
        )}

        {!loading && conflicts.length === 0 && (
          <Alert severity="success">
            <AlertTitle>No Conflicts</AlertTitle>
            Schedule is conflict-free!
          </Alert>
        )}

        {!loading && conflicts.length > 0 && (
          <>
            <Alert severity="warning" sx={{ mb: 2 }}>
              <AlertTitle>Conflicts Found</AlertTitle>
              {conflicts.length} conflict(s) detected in the schedule
            </Alert>

            <List>
              {conflicts.map((conflict) => (
                <Tooltip key={conflict.id} title="Click for AI suggestions">
                  <ListItem
                    button
                    onClick={() => handleConflictClick(conflict)}
                    sx={{
                      mb: 1,
                      border: '1px solid #e0e0e0',
                      borderRadius: '4px',
                      '&:hover': { backgroundColor: '#f5f5f5' },
                    }}
                  >
                    <Box sx={{ mr: 2, display: 'flex', alignItems: 'center' }}>
                      {getSeverityIcon(conflict.severity)}
                    </Box>
                    <ListItemText
                      primary={getConflictTypeLabel(conflict.conflict_type)}
                      secondary={conflict.description}
                    />
                    <Chip
                      label={`Severity: ${conflict.severity}/5`}
                      size="small"
                      color={getSeverityColor(conflict.severity)}
                      variant="outlined"
                    />
                  </ListItem>
                </Tooltip>
              ))}
            </List>
          </>
        )}
      </CardContent>

      {/* Suggestions Dialog */}
      <Dialog
        open={!!selectedConflict}
        onClose={() => {
          setSelectedConflict(null);
          setSuggestions([]);
        }}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>
          {selectedConflict && getConflictTypeLabel(selectedConflict.conflict_type)}
        </DialogTitle>
        <DialogContent>
          {selectedConflict && (
            <>
              <Box sx={{ mb: 2 }}>
                <strong>Issue:</strong> {selectedConflict.description}
              </Box>

              {loadingSuggestions ? (
                <Box sx={{ display: 'flex', justifyContent: 'center', p: 3 }}>
                  <CircularProgress />
                </Box>
              ) : (
                <>
                  <strong>AI Suggestions:</strong>
                  <List>
                    {suggestions.map((suggestion, idx) => (
                      <ListItem key={idx} sx={{ py: 0.5, px: 0 }}>
                        <ListItemText
                          primary={`${idx + 1}. ${suggestion}`}
                          sx={{ '& .MuiListItemText-primary': { fontSize: '0.9rem' } }}
                        />
                      </ListItem>
                    ))}
                  </List>
                  {selectedConflict.resolution_suggestion && (
                    <Alert severity="info" sx={{ mt: 2 }}>
                      <strong>Suggested Fix:</strong>{' '}
                      {selectedConflict.resolution_suggestion}
                    </Alert>
                  )}
                </>
              )}
            </>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSelectedConflict(null)}>Close</Button>
        </DialogActions>
      </Dialog>
    </Card>
  );
};

export default ConflictDetector;
