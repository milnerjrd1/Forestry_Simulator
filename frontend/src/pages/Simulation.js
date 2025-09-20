import React, { useState, useEffect } from 'react';
import {
  Container,
  Grid,
  Card,
  CardContent,
  Typography,
  TextField,
  Button,
  MenuItem,
  Box,
  Alert,
  CircularProgress,
  Stepper,
  Step,
  StepLabel,
  Paper,
} from '@mui/material';
import { PlayArrow as RunIcon, Settings as ConfigIcon } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { apiService } from '../services/apiService';

const Simulation = () => {
  const navigate = useNavigate();
  const [activeStep, setActiveStep] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  
  // Form data
  const [species, setSpecies] = useState('corsican_pine');
  const [location, setLocation] = useState('norfolk');
  const [modelType, setModelType] = useState('hybrid');
  const [simulationYears, setSimulationYears] = useState(50);
  
  // Initial conditions
  const [initialConditions, setInitialConditions] = useState({
    age: 5,
    stems_per_ha: 2500,
    mean_height: 3.0,
    mean_dbh: 5.0,
    basal_area: 5.0,
    volume: 10.0,
    biomass_stem: 5.0,
    biomass_foliage: 2.0,
    biomass_root: 2.0,
    leaf_area_index: 2.0,
  });
  
  // Available options
  const [availableSpecies, setAvailableSpecies] = useState([]);
  const [availableLocations, setAvailableLocations] = useState([]);

  const steps = ['Configure Simulation', 'Set Initial Conditions', 'Run Simulation'];

  useEffect(() => {
    const loadOptions = async () => {
      try {
        const [speciesRes, locationsRes] = await Promise.all([
          apiService.getSpeciesList(),
          apiService.getClimateLocations(),
        ]);
        
        setAvailableSpecies(speciesRes.data.data || []);
        setAvailableLocations(locationsRes.data.data || []);
      } catch (err) {
        setError('Failed to load simulation options');
      }
    };

    loadOptions();
  }, []);

  const handleNext = () => {
    setActiveStep((prevStep) => prevStep + 1);
  };

  const handleBack = () => {
    setActiveStep((prevStep) => prevStep - 1);
  };

  const handleRunSimulation = async () => {
    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      const simulationData = {
        species,
        location,
        model_type: modelType,
        simulation_years: simulationYears,
        initial_conditions: initialConditions,
      };

      const response = await apiService.runSimulation(simulationData);
      
      if (response.data.success) {
        setSuccess('Simulation completed successfully!');
        // Navigate to results page with simulation data
        navigate('/results', { 
          state: { 
            simulationData: response.data,
            parameters: simulationData 
          } 
        });
      } else {
        setError(response.data.message || 'Simulation failed');
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to run simulation');
    } finally {
      setLoading(false);
    }
  };

  const handleInitialConditionChange = (field, value) => {
    setInitialConditions(prev => ({
      ...prev,
      [field]: parseFloat(value) || 0,
    }));
  };

  const renderStepContent = (step) => {
    switch (step) {
      case 0:
        return (
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <TextField
                select
                fullWidth
                label="Species"
                value={species}
                onChange={(e) => setSpecies(e.target.value)}
                helperText="Select the pine species to simulate"
              >
                {availableSpecies.map((spec) => (
                  <MenuItem key={spec.key} value={spec.key}>
                    {spec.name} ({spec.scientific_name})
                  </MenuItem>
                ))}
              </TextField>
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                select
                fullWidth
                label="Location"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                helperText="Select the climate location"
              >
                {availableLocations.map((loc) => (
                  <MenuItem key={loc.key} value={loc.key}>
                    {loc.name} ({loc.location})
                  </MenuItem>
                ))}
              </TextField>
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                select
                fullWidth
                label="Model Type"
                value={modelType}
                onChange={(e) => setModelType(e.target.value)}
                helperText="Choose the growth modeling approach"
              >
                <MenuItem value="allometric">Allometric Model</MenuItem>
                <MenuItem value="process_based">Process-Based Model</MenuItem>
                <MenuItem value="hybrid">Hybrid Model (Recommended)</MenuItem>
              </TextField>
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                type="number"
                fullWidth
                label="Simulation Years"
                value={simulationYears}
                onChange={(e) => setSimulationYears(parseInt(e.target.value) || 50)}
                helperText="Number of years to simulate"
                inputProps={{ min: 1, max: 100 }}
              />
            </Grid>
          </Grid>
        );
      
      case 1:
        return (
          <Grid container spacing={3}>
            <Grid item xs={12}>
              <Typography variant="h6" gutterBottom>
                Initial Stand Conditions
              </Typography>
              <Typography variant="body2" color="text.secondary" paragraph>
                Set the initial conditions for your forest stand. Default values are typical 
                for a 5-year-old Corsican Pine plantation.
              </Typography>
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                type="number"
                fullWidth
                label="Age (years)"
                value={initialConditions.age}
                onChange={(e) => handleInitialConditionChange('age', e.target.value)}
                inputProps={{ min: 1, max: 20, step: 0.1 }}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                type="number"
                fullWidth
                label="Stems per Hectare"
                value={initialConditions.stems_per_ha}
                onChange={(e) => handleInitialConditionChange('stems_per_ha', e.target.value)}
                inputProps={{ min: 500, max: 5000 }}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                type="number"
                fullWidth
                label="Mean Height (m)"
                value={initialConditions.mean_height}
                onChange={(e) => handleInitialConditionChange('mean_height', e.target.value)}
                inputProps={{ min: 0.5, max: 10, step: 0.1 }}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                type="number"
                fullWidth
                label="Mean DBH (cm)"
                value={initialConditions.mean_dbh}
                onChange={(e) => handleInitialConditionChange('mean_dbh', e.target.value)}
                inputProps={{ min: 1, max: 20, step: 0.1 }}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                type="number"
                fullWidth
                label="Basal Area (m²/ha)"
                value={initialConditions.basal_area}
                onChange={(e) => handleInitialConditionChange('basal_area', e.target.value)}
                inputProps={{ min: 1, max: 20, step: 0.1 }}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                type="number"
                fullWidth
                label="Volume (m³/ha)"
                value={initialConditions.volume}
                onChange={(e) => handleInitialConditionChange('volume', e.target.value)}
                inputProps={{ min: 1, max: 50, step: 0.1 }}
              />
            </Grid>
          </Grid>
        );
      
      case 2:
        return (
          <Grid container spacing={3}>
            <Grid item xs={12}>
              <Typography variant="h6" gutterBottom>
                Simulation Summary
              </Typography>
            </Grid>
            <Grid item xs={12} md={6}>
              <Paper sx={{ p: 2 }}>
                <Typography variant="subtitle1" gutterBottom>
                  Configuration
                </Typography>
                <Typography variant="body2">
                  <strong>Species:</strong> {availableSpecies.find(s => s.key === species)?.name || species}
                </Typography>
                <Typography variant="body2">
                  <strong>Location:</strong> {availableLocations.find(l => l.key === location)?.name || location}
                </Typography>
                <Typography variant="body2">
                  <strong>Model:</strong> {modelType.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                </Typography>
                <Typography variant="body2">
                  <strong>Duration:</strong> {simulationYears} years
                </Typography>
              </Paper>
            </Grid>
            <Grid item xs={12} md={6}>
              <Paper sx={{ p: 2 }}>
                <Typography variant="subtitle1" gutterBottom>
                  Initial Conditions
                </Typography>
                <Typography variant="body2">
                  <strong>Age:</strong> {initialConditions.age} years
                </Typography>
                <Typography variant="body2">
                  <strong>Stems/ha:</strong> {initialConditions.stems_per_ha}
                </Typography>
                <Typography variant="body2">
                  <strong>Height:</strong> {initialConditions.mean_height} m
                </Typography>
                <Typography variant="body2">
                  <strong>DBH:</strong> {initialConditions.mean_dbh} cm
                </Typography>
              </Paper>
            </Grid>
          </Grid>
        );
      
      default:
        return null;
    }
  };

  return (
    <Container maxWidth="lg">
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          Forest Growth Simulation
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          Configure and run a comprehensive forest growth simulation
        </Typography>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {success && (
        <Alert severity="success" sx={{ mb: 3 }}>
          {success}
        </Alert>
      )}

      <Card>
        <CardContent>
          <Stepper activeStep={activeStep} sx={{ mb: 4 }}>
            {steps.map((label) => (
              <Step key={label}>
                <StepLabel>{label}</StepLabel>
              </Step>
            ))}
          </Stepper>

          {renderStepContent(activeStep)}

          <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 4 }}>
            <Button
              disabled={activeStep === 0}
              onClick={handleBack}
            >
              Back
            </Button>
            
            <Box>
              {activeStep === steps.length - 1 ? (
                <Button
                  variant="contained"
                  onClick={handleRunSimulation}
                  disabled={loading}
                  startIcon={loading ? <CircularProgress size={20} /> : <RunIcon />}
                >
                  {loading ? 'Running...' : 'Run Simulation'}
                </Button>
              ) : (
                <Button
                  variant="contained"
                  onClick={handleNext}
                >
                  Next
                </Button>
              )}
            </Box>
          </Box>
        </CardContent>
      </Card>
    </Container>
  );
};

export default Simulation;
