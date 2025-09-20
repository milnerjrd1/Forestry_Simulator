import React, { useState, useEffect } from 'react';
import {
  Container,
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  Alert,
  CircularProgress,
  Tabs,
  Tab,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Button,
  MenuItem,
  TextField,
  Chip,
} from '@mui/material';
import {
  Cloud as ClimateIcon,
  Thermostat as TempIcon,
  Water as PrecipIcon,
  WbSunny as SunIcon,
} from '@mui/icons-material';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  BarChart,
  Bar,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
} from 'recharts';
import { apiService } from '../services/apiService';

const ClimateData = () => {
  const [tabValue, setTabValue] = useState(0);
  const [locations, setLocations] = useState([]);
  const [selectedLocation, setSelectedLocation] = useState('norfolk');
  const [climateData, setClimateData] = useState(null);
  const [climateSummary, setClimateSummary] = useState(null);
  const [growingSeason, setGrowingSeason] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadLocations();
  }, []);

  useEffect(() => {
    if (selectedLocation) {
      loadClimateData(selectedLocation);
    }
  }, [selectedLocation]);

  const loadLocations = async () => {
    try {
      const response = await apiService.getClimateLocations();
      setLocations(response.data || []);
      setLoading(false);
    } catch (err) {
      setError('Failed to load climate locations');
      setLoading(false);
    }
  };

  const loadClimateData = async (location) => {
    try {
      setLoading(true);
      setError(null);
      
      // Load climate data - this endpoint exists
      const dataRes = await apiService.getClimateData(location);
      setClimateData(dataRes.data.data);
      
      // Try to load summary and growing season data, but don't fail if they don't exist
      try {
        const summaryRes = await apiService.getClimateSummary(location);
        setClimateSummary(summaryRes.data.data);
      } catch (summaryErr) {
        console.warn('Climate summary not available:', summaryErr);
        setClimateSummary(null);
      }
      
      try {
        const seasonRes = await apiService.getGrowingSeasonAnalysis(location);
        setGrowingSeason(seasonRes.data.data);
      } catch (seasonErr) {
        console.warn('Growing season analysis not available:', seasonErr);
        setGrowingSeason(null);
      }
      
    } catch (err) {
      console.error('Failed to load climate data:', err);
      setError('Failed to load climate data');
    } finally {
      setLoading(false);
    }
  };

  const getSeasonColor = (temp) => {
    if (temp < 5) return '#1976d2'; // Winter - blue
    if (temp < 15) return '#8bc34a'; // Spring/Autumn - green
    return '#ff9800'; // Summer - orange
  };

  if (loading) {
    return (
      <Container maxWidth="lg">
        <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
          <CircularProgress />
        </Box>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg">
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          Climate Data Analysis
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          Explore climate conditions for forest growth modeling
        </Typography>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {/* Location Selector */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Grid container spacing={3} alignItems="center">
            <Grid item xs={12} md={4}>
              <TextField
                select
                fullWidth
                label="Select Location"
                value={selectedLocation}
                onChange={(e) => setSelectedLocation(e.target.value)}
              >
                {locations.map((location) => (
                  <MenuItem key={location.key} value={location.key}>
                    {location.name} ({location.location})
                  </MenuItem>
                ))}
              </TextField>
            </Grid>
            {climateData?.station_info && (
              <Grid item xs={12} md={8}>
                <Box>
                  <Typography variant="h6">
                    {climateData.station_info.name}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Lat: {climateData.station_info.latitude}°, 
                    Lon: {climateData.station_info.longitude}°, 
                    Elevation: {climateData.station_info.elevation}m
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Data Period: {climateData.station_info.data_period}
                  </Typography>
                </Box>
              </Grid>
            )}
          </Grid>
        </CardContent>
      </Card>

      <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
        <Tabs value={tabValue} onChange={(e, newValue) => setTabValue(newValue)}>
          <Tab label="Climate Overview" icon={<ClimateIcon />} />
          <Tab label="Growing Season" icon={<SunIcon />} />
          <Tab label="Monthly Data" icon={<TempIcon />} />
        </Tabs>
      </Box>

      {tabValue === 0 && climateSummary && (
        <Grid container spacing={3}>
          {/* Summary Cards */}
          <Grid item xs={12} md={3}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                  <TempIcon sx={{ mr: 1, color: 'primary.main' }} />
                  <Typography variant="h6">Temperature</Typography>
                </Box>
                <Typography variant="h4" color="primary">
                  {climateSummary.annual_temperature.mean.toFixed(1)}°C
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Range: {climateSummary.annual_temperature.min.toFixed(1)}° to {climateSummary.annual_temperature.max.toFixed(1)}°C
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={3}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                  <PrecipIcon sx={{ mr: 1, color: 'primary.main' }} />
                  <Typography variant="h6">Precipitation</Typography>
                </Box>
                <Typography variant="h4" color="primary">
                  {climateSummary.annual_precipitation.total.toFixed(0)}mm
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Monthly avg: {climateSummary.annual_precipitation.mean_monthly.toFixed(0)}mm
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={3}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                  <SunIcon sx={{ mr: 1, color: 'primary.main' }} />
                  <Typography variant="h6">Solar Energy</Typography>
                </Box>
                <Typography variant="h4" color="primary">
                  {climateSummary.solar_radiation?.annual_total?.toFixed(0) || 'N/A'}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  MJ/m²/year
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={3}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                  <ClimateIcon sx={{ mr: 1, color: 'primary.main' }} />
                  <Typography variant="h6">Growing Season</Typography>
                </Box>
                <Typography variant="h4" color="primary">
                  {climateSummary.growing_season?.total_gdd?.toFixed(0) || 'N/A'}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Growing Degree Days
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          {/* Climate Chart */}
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Annual Climate Pattern
                </Typography>
                {climateData?.monthly_data && (
                  <ResponsiveContainer width="100%" height={400}>
                    <LineChart data={climateData.monthly_data}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month" />
                      <YAxis yAxisId="temp" orientation="left" />
                      <YAxis yAxisId="precip" orientation="right" />
                      <Tooltip />
                      <Legend />
                      <Line
                        yAxisId="temp"
                        type="monotone"
                        dataKey="temperature"
                        stroke="#ff9800"
                        strokeWidth={3}
                        name="Temperature (°C)"
                      />
                      <Line
                        yAxisId="precip"
                        type="monotone"
                        dataKey="precipitation"
                        stroke="#2196f3"
                        strokeWidth={2}
                        name="Precipitation (mm)"
                      />
                    </LineChart>
                  </ResponsiveContainer>
                )}
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {tabValue === 1 && growingSeason && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Growing Season Summary
                </Typography>
                <Box sx={{ mb: 2 }}>
                  <Typography variant="body1">
                    <strong>Growing Season Length:</strong> {growingSeason.growing_season_length} months
                  </Typography>
                  <Typography variant="body1">
                    <strong>Frost-Free Period:</strong> {growingSeason.frost_free_period} months
                  </Typography>
                  <Typography variant="body1">
                    <strong>Total GDD:</strong> {growingSeason.total_growing_degree_days.toFixed(0)}
                  </Typography>
                </Box>

                <Typography variant="subtitle1" gutterBottom>
                  Temperature Extremes
                </Typography>
                <Typography variant="body2">
                  <strong>Coldest Month:</strong> Month {growingSeason.temperature_extremes.coldest_month}
                </Typography>
                <Typography variant="body2">
                  <strong>Warmest Month:</strong> Month {growingSeason.temperature_extremes.warmest_month}
                </Typography>
                <Typography variant="body2">
                  <strong>Annual Range:</strong> {growingSeason.temperature_extremes.annual_range.toFixed(1)}°C
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Water Stress Risk
                </Typography>
                <Box sx={{ mb: 2 }}>
                  <Typography variant="body1">
                    <strong>Dry Months:</strong> {growingSeason.water_stress_risk.dry_months} months
                  </Typography>
                  <Typography variant="body1">
                    <strong>Driest Month:</strong> Month {growingSeason.water_stress_risk.driest_month}
                  </Typography>
                  <Typography variant="body1">
                    <strong>Wettest Month:</strong> Month {growingSeason.water_stress_risk.wettest_month}
                  </Typography>
                </Box>

                <Box>
                  {growingSeason.water_stress_risk.dry_months > 3 && (
                    <Chip
                      label="High Water Stress Risk"
                      color="error"
                      size="small"
                      sx={{ mr: 1, mb: 1 }}
                    />
                  )}
                  {growingSeason.water_stress_risk.dry_months <= 1 && (
                    <Chip
                      label="Low Water Stress Risk"
                      color="success"
                      size="small"
                      sx={{ mr: 1, mb: 1 }}
                    />
                  )}
                </Box>
              </CardContent>
            </Card>
          </Grid>

          {/* Peak Growth Months */}
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Peak Growth Months
                </Typography>
                <TableContainer>
                  <Table>
                    <TableHead>
                      <TableRow>
                        <TableCell>Month</TableCell>
                        <TableCell align="right">Temperature (°C)</TableCell>
                        <TableCell align="right">Growing Degree Days</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {growingSeason.peak_growth_months?.map((month, index) => (
                        <TableRow key={index}>
                          <TableCell>{month.month}</TableCell>
                          <TableCell align="right">{month.temperature.toFixed(1)}</TableCell>
                          <TableCell align="right">{month.growing_degree_days.toFixed(0)}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {tabValue === 2 && climateData?.monthly_data && (
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Monthly Climate Data
            </Typography>
            <TableContainer component={Paper} sx={{ maxHeight: 500 }}>
              <Table stickyHeader>
                <TableHead>
                  <TableRow>
                    <TableCell>Month</TableCell>
                    <TableCell align="right">Temp (°C)</TableCell>
                    <TableCell align="right">Precip (mm)</TableCell>
                    <TableCell align="right">Solar (MJ/m²/day)</TableCell>
                    <TableCell align="right">Sunshine (hrs)</TableCell>
                    <TableCell align="right">Wind (knots)</TableCell>
                    <TableCell align="right">Humidity (%)</TableCell>
                    <TableCell align="right">Frost Days</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {climateData.monthly_data.map((row, index) => (
                    <TableRow key={index}>
                      <TableCell>{row.month}</TableCell>
                      <TableCell 
                        align="right"
                        sx={{ 
                          backgroundColor: `${getSeasonColor(row.temperature)}20`,
                          fontWeight: 'bold'
                        }}
                      >
                        {row.temperature.toFixed(1)}
                      </TableCell>
                      <TableCell align="right">{row.precipitation.toFixed(0)}</TableCell>
                      <TableCell align="right">{row.solar_radiation?.toFixed(1) || 'N/A'}</TableCell>
                      <TableCell align="right">{row.sunshine_hours || 'N/A'}</TableCell>
                      <TableCell align="right">{row.wind_speed?.toFixed(1) || 'N/A'}</TableCell>
                      <TableCell align="right">{row.humidity || 'N/A'}</TableCell>
                      <TableCell align="right">{row.frost_days?.toFixed(0) || 'N/A'}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </CardContent>
        </Card>
      )}
    </Container>
  );
};

export default ClimateData;
