import React, { useState, useEffect } from 'react';
import {
  Container,
  Grid,
  Card,
  CardContent,
  Typography,
  Button,
  Box,
  Alert,
  CircularProgress,
} from '@mui/material';
import {
  PlayArrow as SimulationIcon,
  Park as SpeciesIcon,
  Cloud as ClimateIcon,
  TrendingUp as GrowthIcon,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { apiService } from '../services/apiService';

const Dashboard = () => {
  const navigate = useNavigate();
  const [systemStatus, setSystemStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchSystemStatus = async () => {
      try {
        const health = await apiService.getHealth();
        const species = await apiService.getSpeciesList();
        const locations = await apiService.getClimateLocations();
        
        setSystemStatus({
          health: health.data,
          speciesCount: species.data?.count || 0,
          locationCount: locations.data?.count || 0,
        });
      } catch (err) {
        setError('Failed to load system status');
      } finally {
        setLoading(false);
      }
    };

    fetchSystemStatus();
  }, []);

  const quickActions = [
    {
      title: 'Run Simulation',
      description: 'Start a new forest growth simulation',
      icon: <SimulationIcon fontSize="large" />,
      color: '#2e7d32',
      action: () => navigate('/simulation'),
    },
    {
      title: 'Species Data',
      description: 'View and manage species parameters',
      icon: <SpeciesIcon fontSize="large" />,
      color: '#8bc34a',
      action: () => navigate('/species'),
    },
    {
      title: 'Climate Data',
      description: 'Explore climate conditions',
      icon: <ClimateIcon fontSize="large" />,
      color: '#4fc3f7',
      action: () => navigate('/climate'),
    },
    {
      title: 'View Results',
      description: 'Analyze simulation results',
      icon: <GrowthIcon fontSize="large" />,
      color: '#ff9800',
      action: () => navigate('/results'),
    },
  ];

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
          Forest Growth Simulation Dashboard
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          Professional forestry modeling for Corsican Pine and other species
        </Typography>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {/* System Status */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                System Status
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Status: {systemStatus?.health?.status || 'Unknown'}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Last Updated: {new Date().toLocaleString()}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Available Species
              </Typography>
              <Typography variant="h4" color="primary">
                {systemStatus?.speciesCount || 0}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Pine species configured
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Climate Locations
              </Typography>
              <Typography variant="h4" color="primary">
                {systemStatus?.locationCount || 0}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                UK locations available
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Quick Actions */}
      <Typography variant="h5" component="h2" gutterBottom sx={{ mb: 3 }}>
        Quick Actions
      </Typography>
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {quickActions.map((action, index) => (
          <Grid item xs={12} sm={6} md={3} key={index}>
            <Card
              sx={{
                height: '100%',
                cursor: 'pointer',
                transition: 'transform 0.2s, box-shadow 0.2s',
                '&:hover': {
                  transform: 'translateY(-4px)',
                  boxShadow: '0 4px 20px rgba(0,0,0,0.15)',
                },
              }}
              onClick={action.action}
            >
              <CardContent sx={{ textAlign: 'center', p: 3 }}>
                <Box sx={{ color: action.color, mb: 2 }}>
                  {action.icon}
                </Box>
                <Typography variant="h6" gutterBottom>
                  {action.title}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {action.description}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Featured Information */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                About Corsican Pine
              </Typography>
              <Typography variant="body2" paragraph>
                Corsican Pine (Pinus nigra subsp. laricio) is a commercially important 
                species in UK forestry, particularly suited to the drier lowland areas 
                like Norfolk.
              </Typography>
              <Typography variant="body2" paragraph>
                Key characteristics:
              </Typography>
              <ul style={{ margin: 0, paddingLeft: '20px' }}>
                <li>Yield class: 10-12 m³/ha/year (up to 20 on fertile sites)</li>
                <li>Rotation: 50-70 years</li>
                <li>Drought tolerant</li>
                <li>Requires warm summer climate</li>
              </ul>
              <Button
                variant="outlined"
                sx={{ mt: 2 }}
                onClick={() => navigate('/species')}
              >
                Learn More
              </Button>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Norfolk Climate
              </Typography>
              <Typography variant="body2" paragraph>
                Norfolk provides suitable conditions for Corsican Pine growth with 
                its relatively dry climate and warm summers.
              </Typography>
              <Typography variant="body2" paragraph>
                Climate summary:
              </Typography>
              <ul style={{ margin: 0, paddingLeft: '20px' }}>
                <li>Annual rainfall: ~610mm</li>
                <li>Temperature range: 2°C to 21°C</li>
                <li>Growing season: April to October</li>
                <li>Annual sunshine: 1,512 hours</li>
              </ul>
              <Button
                variant="outlined"
                sx={{ mt: 2 }}
                onClick={() => navigate('/climate')}
              >
                View Climate Data
              </Button>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Container>
  );
};

export default Dashboard;
