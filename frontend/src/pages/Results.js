import React, { useState, useEffect } from 'react';
import { useLocation, useParams } from 'react-router-dom';
import {
  Container,
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  Alert,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Button,
} from '@mui/material';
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
  Area,
  AreaChart,
} from 'recharts';
import { Download as DownloadIcon } from '@mui/icons-material';

const Results = () => {
  const location = useLocation();
  const { simulationId } = useParams();
  const [simulationData, setSimulationData] = useState(null);
  const [parameters, setParameters] = useState(null);
  const [chartData, setChartData] = useState([]);

  useEffect(() => {
    // Get simulation data from navigation state or load from storage
    if (location.state?.simulationData) {
      const { simulationData: simData, parameters: simParams } = location.state;
      setSimulationData(simData);
      setParameters(simParams);
      
      // Transform data for charts
      if (simData.data) {
        const transformed = simData.data.years.map((year, index) => ({
          year: year,
          age: simData.data.age[index],
          volume: simData.data.volume[index],
          height: simData.data.mean_height[index],
          dbh: simData.data.mean_dbh[index],
          stems: simData.data.stems_per_ha[index],
          basal_area: simData.data.basal_area[index],
          biomass_stem: simData.data.biomass_stem[index],
          biomass_foliage: simData.data.biomass_foliage[index],
          biomass_root: simData.data.biomass_root[index],
          lai: simData.data.leaf_area_index[index],
        }));
        setChartData(transformed);
      }
    }
  }, [location.state, simulationId]);

  const exportResults = () => {
    if (!chartData.length) return;
    
    const csvContent = [
      Object.keys(chartData[0]).join(','),
      ...chartData.map(row => Object.values(row).join(','))
    ].join('\n');
    
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `simulation_results_${new Date().toISOString().split('T')[0]}.csv`;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  if (!simulationData) {
    return (
      <Container maxWidth="lg">
        <Alert severity="info">
          No simulation results to display. Please run a simulation first.
        </Alert>
      </Container>
    );
  }

  const finalYear = chartData[chartData.length - 1] || {};
  const yieldClass = finalYear.volume ? (finalYear.volume / finalYear.age).toFixed(1) : 'N/A';

  return (
    <Container maxWidth="lg">
      <Box sx={{ mb: 4, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Box>
          <Typography variant="h4" component="h1" gutterBottom>
            Simulation Results
          </Typography>
          <Typography variant="subtitle1" color="text.secondary">
            {parameters?.species.replace('_', ' ')} simulation for {parameters?.simulation_years} years
          </Typography>
        </Box>
        <Button
          variant="outlined"
          startIcon={<DownloadIcon />}
          onClick={exportResults}
          disabled={!chartData.length}
        >
          Export CSV
        </Button>
      </Box>

      {/* Summary Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography variant="h6" color="primary">
                Final Volume
              </Typography>
              <Typography variant="h4">
                {finalYear.volume?.toFixed(0) || 'N/A'}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                m³/ha
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography variant="h6" color="primary">
                Yield Class
              </Typography>
              <Typography variant="h4">
                {yieldClass}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                m³/ha/year
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography variant="h6" color="primary">
                Final Height
              </Typography>
              <Typography variant="h4">
                {finalYear.height?.toFixed(1) || 'N/A'}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                meters
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography variant="h6" color="primary">
                Final DBH
              </Typography>
              <Typography variant="h4">
                {finalYear.dbh?.toFixed(1) || 'N/A'}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                cm
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Charts */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} lg={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Volume Growth Over Time
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="year" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line 
                    type="monotone" 
                    dataKey="volume" 
                    stroke="#2e7d32" 
                    strokeWidth={2}
                    name="Volume (m³/ha)"
                  />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} lg={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Height and DBH Development
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="year" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line 
                    type="monotone" 
                    dataKey="height" 
                    stroke="#8bc34a" 
                    strokeWidth={2}
                    name="Height (m)"
                  />
                  <Line 
                    type="monotone" 
                    dataKey="dbh" 
                    stroke="#4fc3f7" 
                    strokeWidth={2}
                    name="DBH (cm)"
                  />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} lg={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Biomass Components
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <AreaChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="year" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Area 
                    type="monotone" 
                    dataKey="biomass_root" 
                    stackId="1" 
                    stroke="#795548" 
                    fill="#795548"
                    name="Root Biomass"
                  />
                  <Area 
                    type="monotone" 
                    dataKey="biomass_stem" 
                    stackId="1" 
                    stroke="#2e7d32" 
                    fill="#2e7d32"
                    name="Stem Biomass"
                  />
                  <Area 
                    type="monotone" 
                    dataKey="biomass_foliage" 
                    stackId="1" 
                    stroke="#8bc34a" 
                    fill="#8bc34a"
                    name="Foliage Biomass"
                  />
                </AreaChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} lg={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Stand Density and Basal Area
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="year" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line 
                    type="monotone" 
                    dataKey="stems" 
                    stroke="#ff9800" 
                    strokeWidth={2}
                    name="Stems/ha"
                  />
                  <Line 
                    type="monotone" 
                    dataKey="basal_area" 
                    stroke="#9c27b0" 
                    strokeWidth={2}
                    name="Basal Area (m²/ha)"
                  />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Data Table */}
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Detailed Results Table
          </Typography>
          <TableContainer component={Paper} sx={{ maxHeight: 400 }}>
            <Table stickyHeader>
              <TableHead>
                <TableRow>
                  <TableCell>Year</TableCell>
                  <TableCell align="right">Age</TableCell>
                  <TableCell align="right">Volume (m³/ha)</TableCell>
                  <TableCell align="right">Height (m)</TableCell>
                  <TableCell align="right">DBH (cm)</TableCell>
                  <TableCell align="right">Stems/ha</TableCell>
                  <TableCell align="right">Basal Area (m²/ha)</TableCell>
                  <TableCell align="right">LAI</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {chartData.map((row, index) => (
                  <TableRow key={index}>
                    <TableCell>{row.year}</TableCell>
                    <TableCell align="right">{row.age?.toFixed(1)}</TableCell>
                    <TableCell align="right">{row.volume?.toFixed(1)}</TableCell>
                    <TableCell align="right">{row.height?.toFixed(1)}</TableCell>
                    <TableCell align="right">{row.dbh?.toFixed(1)}</TableCell>
                    <TableCell align="right">{row.stems?.toFixed(0)}</TableCell>
                    <TableCell align="right">{row.basal_area?.toFixed(1)}</TableCell>
                    <TableCell align="right">{row.lai?.toFixed(2)}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </CardContent>
      </Card>

      {/* Management Recommendations */}
      {simulationData.metadata && (
        <Card sx={{ mt: 3 }}>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Management Recommendations
            </Typography>
            <Typography variant="body2" paragraph>
              Based on the simulation results, here are some management considerations:
            </Typography>
            <ul>
              <li>
                <strong>Thinning:</strong> Consider first thinning when basal area reaches 35-40 m²/ha 
                (around year {chartData.findIndex(d => d.basal_area > 35) + 1 || 'N/A'})
              </li>
              <li>
                <strong>Yield Class:</strong> The simulated yield class of {yieldClass} m³/ha/year indicates 
                {parseFloat(yieldClass) > 12 ? ' excellent' : parseFloat(yieldClass) > 8 ? ' good' : ' moderate'} productivity
              </li>
              <li>
                <strong>Rotation:</strong> Based on growth patterns, optimal rotation length appears to be 
                around {Math.round(parameters?.simulation_years * 0.8)}-{parameters?.simulation_years} years
              </li>
              <li>
                <strong>Final Harvest:</strong> Final volume of {finalYear.volume?.toFixed(0)} m³/ha provides 
                substantial timber yield
              </li>
            </ul>
          </CardContent>
        </Card>
      )}
    </Container>
  );
};

export default Results;
