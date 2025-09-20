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
  Chip,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
} from '@mui/material';
import { 
  Park as SpeciesIcon, 
  Info as InfoIcon,
  Compare as CompareIcon 
} from '@mui/icons-material';
import { apiService } from '../services/apiService';

const SpeciesManagement = () => {
  const [tabValue, setTabValue] = useState(0);
  const [species, setSpecies] = useState([]);
  const [selectedSpecies, setSelectedSpecies] = useState(null);
  const [speciesDetails, setSpeciesDetails] = useState(null);
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [detailsOpen, setDetailsOpen] = useState(false);

  useEffect(() => {
    loadSpeciesData();
  }, []);

  const loadSpeciesData = async () => {
    try {
      setLoading(true);
      const [speciesRes, comparisonRes] = await Promise.all([
        apiService.getSpeciesList(),
        apiService.getSpeciesComparison(),
      ]);
      
      setSpecies(speciesRes.data.data || []);
      setComparison(comparisonRes.data.data || {});
    } catch (err) {
      setError('Failed to load species data');
    } finally {
      setLoading(false);
    }
  };

  const handleSpeciesClick = async (speciesKey) => {
    try {
      const [detailsRes, characteristicsRes] = await Promise.all([
        apiService.getSpeciesParameters(speciesKey),
        apiService.getGrowthCharacteristics(speciesKey),
      ]);
      
      setSelectedSpecies(speciesKey);
      setSpeciesDetails({
        parameters: detailsRes.data.data,
        characteristics: characteristicsRes.data.data,
      });
      setDetailsOpen(true);
    } catch (err) {
      setError('Failed to load species details');
    }
  };

  const getToleranceColor = (value) => {
    if (value >= 0.8) return 'success';
    if (value >= 0.6) return 'warning';
    return 'error';
  };

  const getToleranceLabel = (value) => {
    if (value >= 0.8) return 'High';
    if (value >= 0.6) return 'Moderate';
    if (value >= 0.4) return 'Low';
    return 'Very Low';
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
          Species Management
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          Explore pine species parameters and characteristics
        </Typography>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
        <Tabs value={tabValue} onChange={(e, newValue) => setTabValue(newValue)}>
          <Tab label="Species Overview" icon={<SpeciesIcon />} />
          <Tab label="Parameter Comparison" icon={<CompareIcon />} />
        </Tabs>
      </Box>

      {tabValue === 0 && (
        <Grid container spacing={3}>
          {species.map((spec) => (
            <Grid item xs={12} md={6} lg={4} key={spec.key}>
              <Card
                sx={{
                  cursor: 'pointer',
                  transition: 'transform 0.2s, box-shadow 0.2s',
                  '&:hover': {
                    transform: 'translateY(-4px)',
                    boxShadow: '0 4px 20px rgba(0,0,0,0.15)',
                  },
                }}
                onClick={() => handleSpeciesClick(spec.key)}
              >
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                    <SpeciesIcon sx={{ mr: 1, color: 'primary.main' }} />
                    <Typography variant="h6">
                      {spec.name}
                    </Typography>
                  </Box>
                  <Typography variant="body2" color="text.secondary" gutterBottom>
                    {spec.scientific_name}
                  </Typography>
                  <Button
                    size="small"
                    startIcon={<InfoIcon />}
                    sx={{ mt: 1 }}
                  >
                    View Details
                  </Button>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}

      {tabValue === 1 && comparison && (
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Species Parameter Comparison
            </Typography>
            <TableContainer component={Paper}>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Parameter</TableCell>
                    <TableCell align="center">Range</TableCell>
                    <TableCell align="center">Mean</TableCell>
                    <TableCell>Description</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {comparison.ranges && Object.entries(comparison.ranges).map(([param, data]) => (
                    <TableRow key={param}>
                      <TableCell>
                        <strong>{param.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}</strong>
                      </TableCell>
                      <TableCell align="center">
                        {data.min.toFixed(2)} - {data.max.toFixed(2)}
                      </TableCell>
                      <TableCell align="center">
                        {data.mean.toFixed(2)}
                      </TableCell>
                      <TableCell>
                        {getParameterDescription(param)}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </CardContent>
        </Card>
      )}

      {/* Species Details Dialog */}
      <Dialog
        open={detailsOpen}
        onClose={() => setDetailsOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          {selectedSpecies && speciesDetails?.characteristics?.species_info?.name}
          <Typography variant="subtitle2" color="text.secondary">
            {speciesDetails?.characteristics?.species_info?.scientific_name}
          </Typography>
        </DialogTitle>
        <DialogContent>
          {speciesDetails && (
            <Grid container spacing={3}>
              <Grid item xs={12} md={6}>
                <Typography variant="h6" gutterBottom>
                  Growth Potential
                </Typography>
                <Box sx={{ mb: 2 }}>
                  <Typography variant="body2">
                    <strong>Maximum Age:</strong> {speciesDetails.characteristics.growth_potential.max_age} years
                  </Typography>
                  <Typography variant="body2">
                    <strong>Yield Potential:</strong> 
                    <Chip 
                      label={speciesDetails.characteristics.growth_potential.yield_potential}
                      size="small"
                      sx={{ ml: 1 }}
                    />
                  </Typography>
                  <Typography variant="body2">
                    <strong>Growth Rate:</strong> 
                    <Chip 
                      label={speciesDetails.characteristics.growth_potential.growth_rate}
                      size="small"
                      sx={{ ml: 1 }}
                    />
                  </Typography>
                </Box>

                <Typography variant="h6" gutterBottom>
                  Environmental Requirements
                </Typography>
                <Typography variant="body2">
                  <strong>Temperature Range:</strong> {speciesDetails.characteristics.environmental_requirements.temperature_range}
                </Typography>
                <Typography variant="body2">
                  <strong>Optimal Temperature:</strong> {speciesDetails.characteristics.environmental_requirements.optimal_temperature}
                </Typography>
                <Typography variant="body2">
                  <strong>Minimum Precipitation:</strong> {speciesDetails.characteristics.environmental_requirements.minimum_precipitation}
                </Typography>
                <Typography variant="body2">
                  <strong>Optimal Precipitation:</strong> {speciesDetails.characteristics.environmental_requirements.optimal_precipitation}
                </Typography>
              </Grid>

              <Grid item xs={12} md={6}>
                <Typography variant="h6" gutterBottom>
                  Site Adaptability
                </Typography>
                <Box sx={{ mb: 2 }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                    <Typography variant="body2" sx={{ mr: 1 }}>
                      <strong>Drought Tolerance:</strong>
                    </Typography>
                    <Chip 
                      label={speciesDetails.characteristics.site_adaptability.drought_tolerance}
                      size="small"
                      color={getToleranceColor(speciesDetails.parameters.drought_tolerance)}
                    />
                  </Box>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                    <Typography variant="body2" sx={{ mr: 1 }}>
                      <strong>Frost Tolerance:</strong>
                    </Typography>
                    <Chip 
                      label={speciesDetails.characteristics.site_adaptability.frost_tolerance}
                      size="small"
                      color={getToleranceColor(speciesDetails.parameters.frost_tolerance)}
                    />
                  </Box>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                    <Typography variant="body2" sx={{ mr: 1 }}>
                      <strong>Soil Fertility Response:</strong>
                    </Typography>
                    <Chip 
                      label={speciesDetails.characteristics.site_adaptability.soil_fertility_response}
                      size="small"
                      color={getToleranceColor(speciesDetails.parameters.soil_fertility_response)}
                    />
                  </Box>
                </Box>

                <Typography variant="h6" gutterBottom>
                  Management Considerations
                </Typography>
                <Typography variant="body2">
                  <strong>Seed Production Age:</strong> {speciesDetails.characteristics.management_considerations.seed_production_age}
                </Typography>
                <Typography variant="body2">
                  <strong>Recommended Rotation:</strong> {speciesDetails.characteristics.management_considerations.recommended_rotation}
                </Typography>
                <Typography variant="body2">
                  <strong>Thinning Response:</strong> {speciesDetails.characteristics.management_considerations.thinning_response}
                </Typography>
              </Grid>
            </Grid>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDetailsOpen(false)}>Close</Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};

const getParameterDescription = (param) => {
  const descriptions = {
    max_age: 'Maximum rotation age for the species',
    mortality_rate: 'Annual mortality rate under normal conditions',
    temp_opt: 'Optimal temperature for growth',
    precip_opt: 'Optimal annual precipitation',
    alpha: 'Radiation use efficiency for photosynthesis',
    drought_tolerance: 'Ability to withstand water stress',
    frost_tolerance: 'Resistance to frost damage',
  };
  return descriptions[param] || 'Species-specific parameter';
};

export default SpeciesManagement;
