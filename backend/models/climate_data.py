"""
Climate data management for forest growth models.
Handles climate data for different locations with focus on Norfolk, UK.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import json
import os

@dataclass
class ClimateStation:
    """Climate station information"""
    name: str
    location: str
    latitude: float
    longitude: float
    elevation: float
    data_period: str

class ClimateDataManager:
    """Manages climate data for different locations"""
    
    def __init__(self):
        self.climate_data = {}
        self.stations = {}
        self._initialize_default_data()
    
    def _initialize_default_data(self):
        """Initialize default climate data for supported locations"""
        
        # Norfolk, UK climate data (based on Marham station and Norwich data)
        norfolk_station = ClimateStation(
            name="Norfolk",
            location="Norfolk, UK",
            latitude=52.6,
            longitude=0.6,
            elevation=20.0,
            data_period="1961-1990"
        )
        
        # Monthly climate data for Norfolk (based on research)
        norfolk_data = pd.DataFrame({
            'month': range(1, 13),
            'temperature': [4.0, 4.5, 7.0, 10.0, 13.5, 17.0, 19.0, 19.0, 16.5, 12.5, 7.5, 5.0],  # °C
            'precipitation': [54.0, 37.0, 47.0, 45.0, 50.0, 55.0, 49.0, 54.0, 48.0, 53.0, 64.0, 54.0],  # mm
            'solar_radiation': [2.0, 3.5, 6.0, 9.5, 13.5, 15.0, 14.5, 12.0, 8.5, 5.0, 2.5, 1.5],  # MJ/m²/day
            'sunshine_hours': [52, 71, 104, 146, 200, 201, 190, 182, 141, 106, 67, 48],  # hours/month
            'wind_speed': [9.9, 9.7, 10.4, 9.6, 9.3, 8.3, 7.9, 7.9, 8.4, 8.8, 9.7, 10.0],  # knots
            'humidity': [85, 82, 78, 75, 72, 75, 78, 80, 82, 85, 87, 86],  # %
            'frost_days': [13.4, 11.9, 8.4, 3.2, 0.4, 0.0, 0.0, 0.0, 0.1, 1.2, 6.4, 10.9]  # days
        })
        
        # Calculate additional derived variables
        norfolk_data['vpd'] = self._calculate_vpd(norfolk_data['temperature'], norfolk_data['humidity'])
        norfolk_data['growing_degree_days'] = np.maximum(0, norfolk_data['temperature'] - 5.0) * 30
        norfolk_data['day_length'] = self._calculate_day_length(52.6, norfolk_data['month'])
        
        self.climate_data['norfolk'] = norfolk_data
        self.stations['norfolk'] = norfolk_station
        
        # Add additional UK locations for scalability
        
        # Scotland Highlands (cooler, wetter)
        scotland_station = ClimateStation(
            name="Scottish Highlands",
            location="Inverness, Scotland",
            latitude=57.5,
            longitude=-4.2,
            elevation=200.0,
            data_period="1961-1990"
        )
        
        scotland_data = pd.DataFrame({
            'month': range(1, 13),
            'temperature': [2.5, 3.0, 5.0, 7.5, 11.0, 14.0, 15.5, 15.0, 12.5, 9.0, 5.5, 3.5],
            'precipitation': [75.0, 55.0, 60.0, 50.0, 55.0, 65.0, 70.0, 75.0, 70.0, 80.0, 85.0, 80.0],
            'solar_radiation': [1.0, 2.5, 5.0, 8.0, 11.5, 13.0, 12.0, 10.0, 7.0, 4.0, 1.5, 0.8],
            'sunshine_hours': [35, 55, 85, 125, 165, 175, 160, 140, 105, 70, 40, 30],
            'wind_speed': [12.0, 11.5, 11.0, 10.5, 9.5, 8.5, 8.0, 8.5, 9.5, 10.5, 11.5, 12.0],
            'humidity': [88, 85, 82, 78, 75, 78, 82, 85, 87, 88, 90, 89],
            'frost_days': [18.0, 16.0, 12.0, 8.0, 2.0, 0.0, 0.0, 0.0, 1.0, 5.0, 12.0, 16.0]
        })
        
        scotland_data['vpd'] = self._calculate_vpd(scotland_data['temperature'], scotland_data['humidity'])
        scotland_data['growing_degree_days'] = np.maximum(0, scotland_data['temperature'] - 5.0) * 30
        scotland_data['day_length'] = self._calculate_day_length(57.5, scotland_data['month'])
        
        self.climate_data['scotland'] = scotland_data
        self.stations['scotland'] = scotland_station
        
        # Southern England (warmer, drier)
        south_england_station = ClimateStation(
            name="Southern England",
            location="Southampton, England",
            latitude=50.9,
            longitude=-1.4,
            elevation=10.0,
            data_period="1961-1990"
        )
        
        south_england_data = pd.DataFrame({
            'month': range(1, 13),
            'temperature': [5.0, 5.5, 8.0, 11.0, 15.0, 18.5, 21.0, 20.5, 17.5, 13.5, 8.5, 6.0],
            'precipitation': [45.0, 35.0, 40.0, 38.0, 42.0, 45.0, 40.0, 48.0, 42.0, 50.0, 55.0, 50.0],
            'solar_radiation': [2.5, 4.0, 7.0, 10.5, 14.5, 16.5, 15.5, 13.0, 9.5, 6.0, 3.0, 2.0],
            'sunshine_hours': [60, 80, 120, 160, 210, 220, 210, 195, 155, 115, 75, 55],
            'wind_speed': [8.5, 8.0, 8.5, 8.0, 7.5, 7.0, 6.5, 6.8, 7.2, 7.8, 8.2, 8.5],
            'humidity': [82, 78, 75, 72, 70, 72, 75, 78, 80, 82, 84, 83],
            'frost_days': [8.0, 6.5, 4.0, 1.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.5, 3.5, 7.0]
        })
        
        south_england_data['vpd'] = self._calculate_vpd(south_england_data['temperature'], south_england_data['humidity'])
        south_england_data['growing_degree_days'] = np.maximum(0, south_england_data['temperature'] - 5.0) * 30
        south_england_data['day_length'] = self._calculate_day_length(50.9, south_england_data['month'])
        
        self.climate_data['south_england'] = south_england_data
        self.stations['south_england'] = south_england_station
    
    def _calculate_vpd(self, temperature: pd.Series, humidity: pd.Series) -> pd.Series:
        """Calculate vapor pressure deficit (kPa)"""
        # Saturated vapor pressure (kPa)
        es = 0.6108 * np.exp(17.27 * temperature / (temperature + 237.3))
        # Actual vapor pressure
        ea = es * humidity / 100
        # VPD
        return es - ea
    
    def _calculate_day_length(self, latitude: float, month: pd.Series) -> pd.Series:
        """Calculate day length (hours) for given latitude and month"""
        # Simplified calculation
        lat_rad = np.radians(latitude)
        day_of_year = month * 30 - 15  # Approximate day of year
        
        # Solar declination
        declination = np.radians(23.45) * np.sin(np.radians(360 * (284 + day_of_year) / 365))
        
        # Hour angle
        hour_angle = np.arccos(-np.tan(lat_rad) * np.tan(declination))
        
        # Day length in hours
        day_length = 2 * hour_angle * 12 / np.pi
        
        return np.clip(day_length, 6, 18)  # Reasonable bounds
    
    def get_climate_data(self, location: str) -> Optional[pd.DataFrame]:
        """Get climate data for a specific location"""
        return self.climate_data.get(location.lower())
    
    def get_station_info(self, location: str) -> Optional[ClimateStation]:
        """Get station information for a location"""
        return self.stations.get(location.lower())
    
    def get_available_locations(self) -> List[Dict[str, Any]]:
        """Get list of available climate locations"""
        return [
            {
                "key": key,
                "name": station.name,
                "location": station.location,
                "latitude": station.latitude,
                "longitude": station.longitude,
                "elevation": station.elevation
            }
            for key, station in self.stations.items()
        ]
    
    def get_monthly_summary(self, location: str) -> Optional[Dict[str, Any]]:
        """Get monthly climate summary for a location"""
        data = self.get_climate_data(location)
        station = self.get_station_info(location)
        
        if data is None or station is None:
            return None
        
        return {
            "location": station.location,
            "annual_temperature": {
                "mean": data['temperature'].mean(),
                "min": data['temperature'].min(),
                "max": data['temperature'].max()
            },
            "annual_precipitation": {
                "total": data['precipitation'].sum(),
                "mean_monthly": data['precipitation'].mean(),
                "wettest_month": data.loc[data['precipitation'].idxmax(), 'month'],
                "driest_month": data.loc[data['precipitation'].idxmin(), 'month']
            },
            "growing_season": {
                "total_gdd": data['growing_degree_days'].sum(),
                "frost_free_months": len(data[data['frost_days'] == 0])
            },
            "solar_radiation": {
                "annual_total": data['solar_radiation'].sum() * 365 / 12,
                "peak_month": data.loc[data['solar_radiation'].idxmax(), 'month']
            }
        }
    
    def add_location(self, key: str, station: ClimateStation, data: pd.DataFrame):
        """Add a new climate location"""
        # Validate required columns
        required_columns = ['month', 'temperature', 'precipitation', 'solar_radiation']
        if not all(col in data.columns for col in required_columns):
            raise ValueError(f"Climate data must contain columns: {required_columns}")
        
        # Calculate derived variables if not present
        if 'vpd' not in data.columns:
            if 'humidity' in data.columns:
                data['vpd'] = self._calculate_vpd(data['temperature'], data['humidity'])
            else:
                data['vpd'] = 1.0  # Default value
        
        if 'growing_degree_days' not in data.columns:
            data['growing_degree_days'] = np.maximum(0, data['temperature'] - 5.0) * 30
        
        if 'day_length' not in data.columns:
            data['day_length'] = self._calculate_day_length(station.latitude, data['month'])
        
        self.climate_data[key] = data
        self.stations[key] = station
    
    def get_climate_suitability(self, location: str, species_params: Dict[str, Any]) -> Dict[str, Any]:
        """Assess climate suitability for a species at a location"""
        data = self.get_climate_data(location)
        if data is None:
            return {"suitable": False, "reason": "Location not found"}
        
        # Temperature suitability
        temp_suitable = (
            data['temperature'].min() >= species_params.get('temp_min', -10) and
            data['temperature'].max() <= species_params.get('temp_max', 40)
        )
        
        # Precipitation suitability
        annual_precip = data['precipitation'].sum()
        precip_suitable = annual_precip >= species_params.get('precip_min', 300)
        
        # Growing season length
        growing_months = len(data[data['temperature'] > 5])
        
        # Overall suitability score (0-1)
        temp_score = min(1.0, max(0.0, 1.0 - abs(data['temperature'].mean() - species_params.get('temp_opt', 15)) / 15))
        precip_score = min(1.0, max(0.0, 1.0 - abs(annual_precip - species_params.get('precip_opt', 600)) / 600))
        
        overall_score = (temp_score + precip_score) / 2
        
        return {
            "suitable": temp_suitable and precip_suitable,
            "overall_score": overall_score,
            "temperature_suitable": temp_suitable,
            "precipitation_suitable": precip_suitable,
            "growing_season_months": growing_months,
            "annual_precipitation": annual_precip,
            "mean_temperature": data['temperature'].mean(),
            "recommendations": self._get_climate_recommendations(data, species_params)
        }
    
    def _get_climate_recommendations(self, data: pd.DataFrame, species_params: Dict[str, Any]) -> List[str]:
        """Generate climate-based management recommendations"""
        recommendations = []
        
        # Temperature recommendations
        if data['temperature'].min() < species_params.get('temp_min', -10):
            recommendations.append("Consider frost protection measures during establishment")
        
        if data['temperature'].max() > species_params.get('temp_opt', 15) + 10:
            recommendations.append("Monitor for heat stress during summer months")
        
        # Precipitation recommendations
        annual_precip = data['precipitation'].sum()
        if annual_precip < species_params.get('precip_opt', 600):
            recommendations.append("Consider irrigation during dry periods")
        
        # Seasonal recommendations
        dry_months = len(data[data['precipitation'] < 30])
        if dry_months > 3:
            recommendations.append("Plan for extended dry periods - consider drought-tolerant management")
        
        return recommendations
    
    def export_climate_data(self, location: str, filepath: str):
        """Export climate data to CSV file"""
        data = self.get_climate_data(location)
        if data is not None:
            data.to_csv(filepath, index=False)
    
    def import_climate_data(self, location: str, filepath: str, station_info: Dict[str, Any]):
        """Import climate data from CSV file"""
        if os.path.exists(filepath):
            data = pd.read_csv(filepath)
            station = ClimateStation(**station_info)
            self.add_location(location, station, data)
