"""React page for teaching load reports."""

import React, { useEffect, useState } from 'react';
import {
  Container,
  Box,
  Card,
  CardContent,
  CardHeader,
  Grid,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Button,
  CircularProgress,
  Alert,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
} from '@mui/material';
import {
  Download as DownloadIcon,
  Print as PrintIcon,
} from '@mui/icons-material';
import { apiClient } from '../../services/api';
import type { Instructor, Schedule } from '../../types/api';

interface TeachingLoad {
  instructor_id: number;
  instructor_name: string;
  department: string;
  total_hours: number;
  max_hours: number;
  load_percentage: number;
  courses: Array<{
    code: string;
    title: string;
    hours: number;
  }>;
}

const TeachingLoadReport: React.FC = () => {
  const [semesterId, setSemesterId] = useState<number | ''>(1);
  const [semesters, setSemesters] = useState<Array<{ id: number; name: string }>>([]);
  const [loads, setLoads] = useState<TeachingLoad[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchSemesters();
  }, []);

  useEffect(() => {
    if (semesterId) {
      fetchTeachingLoad();
    }
  }, [semesterId]);

  const fetchSemesters = async () => {
    try {
      const response = await apiClient.get('/semesters');
      setSemesters(response.data.data || []);
    } catch (err) {
      console.error('Error fetching semesters:', err);
    }
  };

  const fetchTeachingLoad = async () => {
    if (!semesterId) return;

    setLoading(true);
    setError(null);
    try {
      const response = await apiClient.get(`/reports/teaching-load`, {
        params: { semester_id: semesterId },
      });
      setLoads(response.data.data || []);
    } catch (err) {
      setError('Failed to fetch teaching load data');
      console.error('Error fetching teaching load:', err);
    } finally {
      setLoading(false);
    }
  };

  const downloadReport = async (format: 'pdf' | 'excel') => {
    if (!semesterId) return;

    try {
      const response = await apiClient.get(`/reports/teaching-load`, {
        params: {
          semester_id: semesterId,
          format,
        },
        responseType: 'blob',
      });

      // Create download link
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `teaching-load.${format}`);
      document.body.appendChild(link);
      link.click();
      link.parentNode?.removeChild(link);
    } catch (err) {
      console.error(`Error downloading ${format}:`, err);
    }
  };

  const getLoadColor = (percentage: number): 'success' | 'warning' | 'error' => {
    if (percentage <= 80) return 'success';
    if (percentage <= 100) return 'warning';
    return 'error';
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Box sx={{ mb: 4 }}>
        <h1>Teaching Load Report</h1>
      </Box>

      {/* Controls */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} sm={6}>
              <FormControl fullWidth>
                <InputLabel>Semester</InputLabel>
                <Select
                  value={semesterId}
                  label="Semester"
                  onChange={(e) => setSemesterId(e.target.value as number)}
                >
                  {semesters.map((sem) => (
                    <MenuItem key={sem.id} value={sem.id}>
                      {sem.name}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6}>
              <Box sx={{ display: 'flex', gap: 1 }}>
                <Button
                  variant="outlined"
                  startIcon={<DownloadIcon />}
                  onClick={() => downloadReport('pdf')}
                  disabled={loading}
                >
                  PDF
                </Button>
                <Button
                  variant="outlined"
                  startIcon={<DownloadIcon />}
                  onClick={() => downloadReport('excel')}
                  disabled={loading}
                >
                  Excel
                </Button>
                <Button
                  variant="outlined"
                  startIcon={<PrintIcon />}
                  onClick={() => window.print()}
                >
                  Print
                </Button>
              </Box>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {error && <Alert severity="error">{error}</Alert>}

      {loading ? (
        <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
          <CircularProgress />
        </Box>
      ) : (
        <>
          {/* Chart */}
          <Card sx={{ mb: 3 }}>
            <CardHeader title="Teaching Load by Instructor" />
            <CardContent>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={loads}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="instructor_name" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="total_hours" fill="#8884d8" name="Total Hours" />
                  <Bar dataKey="max_hours" fill="#82ca9d" name="Max Hours" />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          {/* Table */}
          <Card>
            <CardHeader title="Detailed Teaching Load" />
            <CardContent>
              <TableContainer component={Paper}>
                <Table>
                  <TableHead>
                    <TableRow sx={{ backgroundColor: '#f5f5f5' }}>
                      <TableCell>Instructor</TableCell>
                      <TableCell>Department</TableCell>
                      <TableCell align="right">Hours</TableCell>
                      <TableCell align="right">Max Hours</TableCell>
                      <TableCell align="right">Load %</TableCell>
                      <TableCell>Status</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {loads.map((load) => (
                      <TableRow key={load.instructor_id}>
                        <TableCell>{load.instructor_name}</TableCell>
                        <TableCell>{load.department}</TableCell>
                        <TableCell align="right">{load.total_hours}</TableCell>
                        <TableCell align="right">{load.max_hours}</TableCell>
                        <TableCell align="right">
                          <Chip
                            label={`${load.load_percentage.toFixed(1)}%`}
                            color={getLoadColor(load.load_percentage)}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>
                          {load.load_percentage > 100 ? (
                            <Chip label="Overloaded" color="error" size="small" />
                          ) : load.load_percentage > 80 ? (
                            <Chip label="High" color="warning" size="small" />
                          ) : (
                            <Chip label="Normal" color="success" size="small" />
                          )}
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </>
      )}
    </Container>
  );
};

export default TeachingLoadReport;
