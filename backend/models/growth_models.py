"""
Forest growth models for pine species simulation.
Implements allometric, process-based, and hybrid modeling approaches.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod
import math

@dataclass
class TreeStand:
    """Represents a forest stand with tree population and characteristics"""
    age: float  # years
    stems_per_ha: float
    mean_height: float  # meters
    mean_dbh: float  # diameter at breast height (cm)
    basal_area: float  # m²/ha
    volume: float  # m³/ha
    biomass_stem: float  # tonnes/ha
    biomass_foliage: float  # tonnes/ha
    biomass_root: float  # tonnes/ha
    leaf_area_index: float  # LAI

class GrowthModel(ABC):
    """Abstract base class for forest growth models"""
    
    def __init__(self, species_params: Dict[str, Any]):
        self.species_params = species_params
    
    @abstractmethod
    def predict_growth(self, stand: TreeStand, climate_data: Dict[str, float], time_step: float = 1.0) -> TreeStand:
        """Predict growth for one time step"""
        pass

class AllometricModel(GrowthModel):
    """
    Allometric growth model based on empirical relationships
    Uses height-diameter relationships and biomass equations
    """
    
    def __init__(self, species_params: Dict[str, Any]):
        super().__init__(species_params)
        
        # Corsican Pine allometric parameters (from research)
        self.height_dbh_a = species_params.get('height_dbh_a', 1.3)  # Height-DBH relationship
        self.height_dbh_b = species_params.get('height_dbh_b', 0.85)
        self.volume_a = species_params.get('volume_a', 0.0001)  # Volume equation parameters
        self.volume_b = species_params.get('volume_b', 2.0)
        self.volume_c = species_params.get('volume_c', 1.0)
        self.mortality_rate = species_params.get('mortality_rate', 0.02)  # Annual mortality
        self.max_age = species_params.get('max_age', 70)  # Maximum rotation age
        
    def predict_growth(self, stand: TreeStand, climate_data: Dict[str, float], time_step: float = 1.0) -> TreeStand:
        """Predict growth using allometric relationships"""
        
        # Climate growth modifier (simplified)
        temp_modifier = self._temperature_modifier(climate_data.get('temperature', 10))
        precip_modifier = self._precipitation_modifier(climate_data.get('precipitation', 50))
        climate_modifier = temp_modifier * precip_modifier
        
        # Age-related growth decline
        age_modifier = self._age_modifier(stand.age)
        
        # Overall growth modifier
        growth_modifier = climate_modifier * age_modifier
        
        # DBH increment (cm/year)
        dbh_increment = self._calculate_dbh_increment(stand) * growth_modifier * time_step
        new_dbh = stand.mean_dbh + dbh_increment
        
        # Height from DBH relationship
        new_height = self.height_dbh_a * (new_dbh ** self.height_dbh_b)
        
        # Mortality
        mortality_rate = self.mortality_rate * (1 + (stand.age / self.max_age))
        new_stems = stand.stems_per_ha * (1 - mortality_rate * time_step)
        
        # Basal area (m²/ha)
        new_basal_area = (np.pi * (new_dbh / 200) ** 2) * new_stems
        
        # Volume using allometric equation (per tree, then multiply by stems)
        volume_per_tree = self.volume_a * (new_dbh ** self.volume_b) * (new_height ** self.volume_c)
        new_volume = volume_per_tree * new_stems
        
        # Biomass allocation
        biomass_stem = new_volume * 0.45  # Wood density factor
        biomass_foliage = biomass_stem * 0.15  # Foliage ratio
        biomass_root = biomass_stem * 0.25  # Root ratio
        
        # Leaf Area Index
        lai = biomass_foliage * 8.0  # Specific leaf area factor
        
        return TreeStand(
            age=stand.age + time_step,
            stems_per_ha=new_stems,
            mean_height=new_height,
            mean_dbh=new_dbh,
            basal_area=new_basal_area,
            volume=new_volume,
            biomass_stem=biomass_stem,
            biomass_foliage=biomass_foliage,
            biomass_root=biomass_root,
            leaf_area_index=lai
        )
    
    def _calculate_dbh_increment(self, stand: TreeStand) -> float:
        """Calculate annual DBH increment"""
        # Base increment decreases with age and competition
        base_increment = 1.2  # cm/year for young trees
        age_factor = max(0.3, 1.0 - (stand.age / self.max_age))  # Age effect
        competition_factor = max(0.2, 1.0 - (stand.basal_area / 50.0))  # Competition effect
        return base_increment * age_factor * competition_factor
    
    def _temperature_modifier(self, temperature: float) -> float:
        """Temperature growth modifier (0-1 scale)"""
        # Optimal temperature around 15°C for Corsican Pine
        optimal_temp = 15.0
        return max(0.1, 1.0 - abs(temperature - optimal_temp) / 20.0)
    
    def _precipitation_modifier(self, precipitation: float) -> float:
        """Precipitation growth modifier (0-1 scale)"""
        # Optimal precipitation around 600mm for Corsican Pine
        if precipitation < 400:
            return 0.5 + (precipitation - 200) / 400
        elif precipitation > 800:
            return 1.0 - (precipitation - 800) / 1000
        else:
            return 1.0
    
    def _age_modifier(self, age: float) -> float:
        """Age-related growth decline"""
        if age < 10:
            return 0.8 + age * 0.02  # Growth increases early
        elif age < 30:
            return 1.0  # Peak growth
        else:
            return max(0.3, 1.0 - (age - 30) / 40)  # Decline after 30 years

class ProcessBasedModel(GrowthModel):
    """
    Process-based growth model inspired by 3-PG
    Uses radiation use efficiency and physiological processes
    """
    
    def __init__(self, species_params: Dict[str, Any]):
        super().__init__(species_params)
        
        # 3-PG inspired parameters for Corsican Pine
        self.alpha = species_params.get('alpha', 0.055)  # Radiation use efficiency (mol C/mol PAR)
        self.y = species_params.get('y', 0.47)  # Ratio NPP/GPP
        self.max_age = species_params.get('max_age', 70)
        self.n_age = species_params.get('n_age', 4)  # Age modifier parameter
        self.r_age = species_params.get('r_age', 0.95)  # Age modifier parameter
        self.sla = species_params.get('sla', 5.0)  # Specific leaf area (m²/kg)
        self.k = species_params.get('k', 0.5)  # Light extinction coefficient
        
        # Allocation parameters
        self.p_fs = species_params.get('p_fs', 0.25)  # Foliage:stem ratio
        self.p_r = species_params.get('p_r', 0.25)  # Root:shoot ratio
        
    def predict_growth(self, stand: TreeStand, climate_data: Dict[str, float], time_step: float = 1.0) -> TreeStand:
        """Predict growth using process-based approach"""
        
        # Environmental modifiers
        temp_modifier = self._temperature_modifier(climate_data.get('temperature', 10))
        vpd_modifier = self._vpd_modifier(climate_data.get('vpd', 1.0))
        soil_water_modifier = self._soil_water_modifier(climate_data.get('precipitation', 50))
        age_modifier = self._age_modifier(stand.age)
        
        # Combined environmental modifier
        env_modifier = temp_modifier * vpd_modifier * soil_water_modifier * age_modifier
        
        # Photosynthetically active radiation (MJ/m²/month)
        par = climate_data.get('solar_radiation', 10) * 0.5  # Assume 50% of solar is PAR
        
        # Light interception
        light_interception = 1 - np.exp(-self.k * stand.leaf_area_index)
        
        # Gross primary production (GPP)
        gpp = self.alpha * par * light_interception * env_modifier * 30  # Monthly
        
        # Net primary production (NPP)
        npp = gpp * self.y
        
        # Biomass increment (tonnes/ha/month)
        biomass_increment = npp * time_step / 12  # Convert to annual if needed
        
        # Allocation to different components
        foliage_increment = biomass_increment * self.p_fs / (1 + self.p_fs + self.p_r)
        stem_increment = biomass_increment * 1.0 / (1 + self.p_fs + self.p_r)
        root_increment = biomass_increment * self.p_r / (1 + self.p_fs + self.p_r)
        
        # Update biomass
        new_biomass_foliage = stand.biomass_foliage + foliage_increment
        new_biomass_stem = stand.biomass_stem + stem_increment
        new_biomass_root = stand.biomass_root + root_increment
        
        # Update LAI
        new_lai = new_biomass_foliage * self.sla
        
        # Mortality (simplified)
        mortality_rate = 0.02 * (1 + stand.age / self.max_age)
        new_stems = stand.stems_per_ha * (1 - mortality_rate * time_step)
        
        # Update dimensional variables (simplified relationships)
        new_volume = new_biomass_stem / 0.45  # Inverse of wood density
        new_dbh = stand.mean_dbh + (stem_increment / stand.stems_per_ha) * 100  # Rough conversion
        new_height = 1.3 * (new_dbh ** 0.85)  # Height-DBH relationship
        new_basal_area = (np.pi * (new_dbh / 200) ** 2) * new_stems
        
        return TreeStand(
            age=stand.age + time_step,
            stems_per_ha=new_stems,
            mean_height=new_height,
            mean_dbh=new_dbh,
            basal_area=new_basal_area,
            volume=new_volume,
            biomass_stem=new_biomass_stem,
            biomass_foliage=new_biomass_foliage,
            biomass_root=new_biomass_root,
            leaf_area_index=new_lai
        )
    
    def _temperature_modifier(self, temperature: float) -> float:
        """Temperature modifier for photosynthesis"""
        # Optimal around 20°C
        if temperature < 0:
            return 0.0
        elif temperature < 10:
            return temperature / 10
        elif temperature < 25:
            return 1.0
        else:
            return max(0.1, 1.0 - (temperature - 25) / 15)
    
    def _vpd_modifier(self, vpd: float) -> float:
        """Vapor pressure deficit modifier"""
        # VPD in kPa, optimal around 1 kPa
        return max(0.2, 1.0 - vpd / 3.0)
    
    def _soil_water_modifier(self, precipitation: float) -> float:
        """Soil water availability modifier"""
        # Simplified relationship with precipitation
        if precipitation < 20:
            return 0.2
        elif precipitation < 40:
            return 0.2 + (precipitation - 20) / 20 * 0.6
        else:
            return min(1.0, 0.8 + (precipitation - 40) / 60 * 0.2)
    
    def _age_modifier(self, age: float) -> float:
        """Age-related decline in physiological efficiency"""
        if age >= self.max_age:
            return 0.1
        else:
            rel_age = age / self.max_age
            return self.r_age * (1 - rel_age ** self.n_age)

class HybridModel(GrowthModel):
    """
    Hybrid model combining allometric and process-based approaches
    Uses process-based for environmental responses and allometric for structure
    """
    
    def __init__(self, species_params: Dict[str, Any]):
        super().__init__(species_params)
        self.allometric_model = AllometricModel(species_params)
        self.process_model = ProcessBasedModel(species_params)
        
        # Weighting factors
        self.allometric_weight = species_params.get('allometric_weight', 0.6)
        self.process_weight = species_params.get('process_weight', 0.4)
    
    def predict_growth(self, stand: TreeStand, climate_data: Dict[str, float], time_step: float = 1.0) -> TreeStand:
        """Predict growth using hybrid approach"""
        
        # Get predictions from both models
        allometric_result = self.allometric_model.predict_growth(stand, climate_data, time_step)
        process_result = self.process_model.predict_growth(stand, climate_data, time_step)
        
        # Weighted combination
        return TreeStand(
            age=stand.age + time_step,
            stems_per_ha=self._weighted_average(allometric_result.stems_per_ha, process_result.stems_per_ha),
            mean_height=self._weighted_average(allometric_result.mean_height, process_result.mean_height),
            mean_dbh=self._weighted_average(allometric_result.mean_dbh, process_result.mean_dbh),
            basal_area=self._weighted_average(allometric_result.basal_area, process_result.basal_area),
            volume=self._weighted_average(allometric_result.volume, process_result.volume),
            biomass_stem=self._weighted_average(allometric_result.biomass_stem, process_result.biomass_stem),
            biomass_foliage=self._weighted_average(allometric_result.biomass_foliage, process_result.biomass_foliage),
            biomass_root=self._weighted_average(allometric_result.biomass_root, process_result.biomass_root),
            leaf_area_index=self._weighted_average(allometric_result.leaf_area_index, process_result.leaf_area_index)
        )
    
    def _weighted_average(self, allometric_val: float, process_val: float) -> float:
        """Calculate weighted average of two model predictions"""
        return (self.allometric_weight * allometric_val + 
                self.process_weight * process_val)

class GrowthSimulator:
    """Main simulator class that orchestrates growth modeling"""
    
    def __init__(self, species_params: Dict[str, Any], climate_data: pd.DataFrame, model_type: str = "hybrid"):
        self.species_params = species_params
        self.climate_data = climate_data
        
        # Initialize appropriate model
        if model_type == "allometric":
            self.model = AllometricModel(species_params)
        elif model_type == "process_based":
            self.model = ProcessBasedModel(species_params)
        elif model_type == "hybrid":
            self.model = HybridModel(species_params)
        else:
            raise ValueError(f"Unknown model type: {model_type}")
    
    def simulate(self, initial_conditions: Dict[str, Any], years: int) -> Dict[str, Any]:
        """Run growth simulation for specified number of years"""
        
        # Initialize stand with provided conditions
        stand = TreeStand(
            age=initial_conditions['age'],
            stems_per_ha=initial_conditions['stems_per_ha'],
            mean_height=initial_conditions['mean_height'],
            mean_dbh=initial_conditions['mean_dbh'],
            basal_area=initial_conditions['basal_area'],
            volume=initial_conditions['volume'],
            biomass_stem=initial_conditions['biomass_stem'],
            biomass_foliage=initial_conditions['biomass_foliage'],
            biomass_root=initial_conditions['biomass_root'],
            leaf_area_index=initial_conditions['leaf_area_index']
        )
        
        # Storage for results
        results = {
            'years': [],
            'age': [],
            'stems_per_ha': [],
            'mean_height': [],
            'mean_dbh': [],
            'basal_area': [],
            'volume': [],
            'biomass_stem': [],
            'biomass_foliage': [],
            'biomass_root': [],
            'leaf_area_index': []
        }
        
        # Store initial conditions
        results['years'].append(0)
        results['age'].append(stand.age)
        results['stems_per_ha'].append(stand.stems_per_ha)
        results['mean_height'].append(stand.mean_height)
        results['mean_dbh'].append(stand.mean_dbh)
        results['basal_area'].append(stand.basal_area)
        results['volume'].append(stand.volume)
        results['biomass_stem'].append(stand.biomass_stem)
        results['biomass_foliage'].append(stand.biomass_foliage)
        results['biomass_root'].append(stand.biomass_root)
        results['leaf_area_index'].append(stand.leaf_area_index)
        
        # Run simulation
        for year in range(years):
            # Get climate data for this year (cycle through available data)
            climate_idx = year % len(self.climate_data)
            climate_row = self.climate_data.iloc[climate_idx]
            
            climate_dict = {
                'temperature': climate_row.get('temperature', 10),
                'precipitation': climate_row.get('precipitation', 50),
                'solar_radiation': climate_row.get('solar_radiation', 10),
                'vpd': climate_row.get('vpd', 1.0)
            }
            
            # Predict growth
            stand = self.model.predict_growth(stand, climate_dict)
            
            # Store results
            results['years'].append(year + 1)
            results['age'].append(stand.age)
            results['stems_per_ha'].append(stand.stems_per_ha)
            results['mean_height'].append(stand.mean_height)
            results['mean_dbh'].append(stand.mean_dbh)
            results['basal_area'].append(stand.basal_area)
            results['volume'].append(stand.volume)
            results['biomass_stem'].append(stand.biomass_stem)
            results['biomass_foliage'].append(stand.biomass_foliage)
            results['biomass_root'].append(stand.biomass_root)
            results['leaf_area_index'].append(stand.leaf_area_index)
        
        return results
