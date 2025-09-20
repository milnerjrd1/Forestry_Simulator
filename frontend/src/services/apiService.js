import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
apiClient.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response?.status === 404) {
      console.error('Resource not found:', error.response.data);
    } else if (error.response?.status >= 500) {
      console.error('Server error:', error.response.data);
    }
    return Promise.reject(error);
  }
);

export const apiService = {
  // Health and system status
  getHealth: () => apiClient.get('/api/v1/health'),
  
  // Simulation endpoints
  runSimulation: (simulationData) => 
    apiClient.post('/api/v1/simulation/run', simulationData),
  
  compareScenarios: (scenarios) => 
    apiClient.post('/api/v1/simulation/compare-scenarios', scenarios),
  
  calculateYieldClass: (species, location, age = 50) => 
    apiClient.get(`/api/v1/simulation/yield-class/${species}/${location}?age=${age}`),
  
  getGrowthProjection: (species, location, years = 50, stemsPerHa = 2500) => 
    apiClient.get(`/api/v1/simulation/growth-projection/${species}/${location}?years=${years}&stems_per_ha=${stemsPerHa}`),
  
  // Species endpoints
  getSpeciesList: () => apiClient.get('/api/v1/species/list'),
  
  getSpeciesParameters: (speciesKey) => 
    apiClient.get(`/api/v1/species/${speciesKey}`),
  
  validateSpeciesParameters: (speciesKey) => 
    apiClient.get(`/api/v1/species/${speciesKey}/validation`),
  
  updateSpeciesParameter: (speciesKey, parameter, value) => 
    apiClient.put(`/api/v1/species/${speciesKey}/parameter`, { parameter, value }),
  
  getSpeciesComparison: () => 
    apiClient.get('/api/v1/species/comparison/all'),
  
  getGrowthCharacteristics: (speciesKey) => 
    apiClient.get(`/api/v1/species/${speciesKey}/growth-characteristics`),
  
  // Climate endpoints
  getClimateLocations: () => apiClient.get('/api/v1/locations/available'),
  
  getClimateData: (location) => 
    apiClient.get(`/api/v1/climate/${location}`),
  
  getClimateSummary: (location) => 
    apiClient.get(`/api/v1/climate/${location}/summary`),
  
  assessClimateSuitability: (location, species) => 
    apiClient.get(`/api/v1/climate/${location}/suitability/${species}`),
  
  getGrowingSeasonAnalysis: (location) => 
    apiClient.get(`/api/v1/climate/${location}/growing-season`),
  
  compareClimateLocations: (locations) => 
    apiClient.get(`/api/v1/climate/compare/locations?locations=${locations.join(',')}`),
  
  // Legacy simulation endpoint
  simulate: (simulationData) => 
    apiClient.post('/api/v1/simulate', simulationData),
  
  getAvailableSpecies: () => 
    apiClient.get('/api/v1/species/available'),
  
  getAvailableLocations: () => 
    apiClient.get('/api/v1/locations/available'),
};

export default apiService;
