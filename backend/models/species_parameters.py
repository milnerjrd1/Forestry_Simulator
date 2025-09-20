"""
Species parameter management for forest growth models.
Contains parameterization for different pine species with focus on Corsican Pine.
"""

import json
import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

@dataclass
class SpeciesParameters:
    """Data class for species-specific growth parameters"""
    name: str
    scientific_name: str
    
    # Allometric parameters
    height_dbh_a: float  # Height-DBH relationship: H = a * DBH^b
    height_dbh_b: float
    volume_a: float      # Volume equation: V = a * DBH^b * H^c
    volume_b: float
    volume_c: float
    
    # Physiological parameters (3-PG inspired)
    alpha: float         # Radiation use efficiency (mol C/mol PAR)
    y: float            # Ratio NPP/GPP
    sla: float          # Specific leaf area (m²/kg)
    k: float            # Light extinction coefficient
    
    # Allocation parameters
    p_fs: float         # Foliage:stem ratio
    p_r: float          # Root:shoot ratio
    
    # Environmental response parameters
    temp_min: float     # Minimum temperature for growth (°C)
    temp_opt: float     # Optimal temperature for growth (°C)
    temp_max: float     # Maximum temperature for growth (°C)
    precip_min: float   # Minimum precipitation for growth (mm/month)
    precip_opt: float   # Optimal precipitation for growth (mm/month)
    
    # Life cycle parameters
    max_age: float      # Maximum rotation age (years)
    mortality_rate: float  # Base annual mortality rate
    seed_production_age: float  # Age when seed production begins
    
    # Site requirements
    soil_fertility_response: float  # Response to soil fertility (0-1)
    drought_tolerance: float        # Drought tolerance (0-1)
    frost_tolerance: float          # Frost tolerance (0-1)
    
    # Model weighting (for hybrid model)
    allometric_weight: float
    process_weight: float

class SpeciesParameterManager:
    """Manages species parameters and provides access to parameterization data"""
    
    def __init__(self):
        self.species_data = {}
        self._initialize_default_parameters()
    
    def _initialize_default_parameters(self):
        """Initialize default parameters for supported species"""
        
        # Corsican Pine (Pinus nigra subsp. laricio) - Primary focus
        corsican_pine = SpeciesParameters(
            name="Corsican Pine",
            scientific_name="Pinus nigra subsp. laricio",
            
            # Allometric parameters (based on research)
            height_dbh_a=1.3,
            height_dbh_b=0.85,
            volume_a=0.0002,  # Adjusted for realistic volume growth
            volume_b=2.0,
            volume_c=1.0,
            
            # Physiological parameters
            alpha=0.055,  # Radiation use efficiency
            y=0.47,       # NPP/GPP ratio
            sla=5.0,      # Specific leaf area
            k=0.5,        # Light extinction coefficient
            
            # Allocation parameters
            p_fs=0.25,    # Foliage:stem ratio
            p_r=0.25,     # Root:shoot ratio
            
            # Environmental response
            temp_min=0.0,
            temp_opt=15.0,
            temp_max=35.0,
            precip_min=300.0,
            precip_opt=600.0,
            
            # Life cycle
            max_age=70.0,
            mortality_rate=0.02,
            seed_production_age=25.0,
            
            # Site requirements (based on Norfolk conditions)
            soil_fertility_response=0.8,
            drought_tolerance=0.7,
            frost_tolerance=0.6,
            
            # Model weights
            allometric_weight=0.6,
            process_weight=0.4
        )
        
        # Scots Pine (Pinus sylvestris) - For comparison and extension
        scots_pine = SpeciesParameters(
            name="Scots Pine",
            scientific_name="Pinus sylvestris",
            
            # Allometric parameters
            height_dbh_a=1.2,
            height_dbh_b=0.9,
            volume_a=0.00008,
            volume_b=2.1,
            volume_c=0.9,
            
            # Physiological parameters
            alpha=0.050,
            y=0.45,
            sla=4.5,
            k=0.45,
            
            # Allocation parameters
            p_fs=0.30,
            p_r=0.30,
            
            # Environmental response
            temp_min=-5.0,
            temp_opt=12.0,
            temp_max=30.0,
            precip_min=400.0,
            precip_opt=700.0,
            
            # Life cycle
            max_age=80.0,
            mortality_rate=0.018,
            seed_production_age=20.0,
            
            # Site requirements
            soil_fertility_response=0.7,
            drought_tolerance=0.8,
            frost_tolerance=0.9,
            
            # Model weights
            allometric_weight=0.7,
            process_weight=0.3
        )
        
        # Maritime Pine (Pinus pinaster) - For Mediterranean conditions
        maritime_pine = SpeciesParameters(
            name="Maritime Pine",
            scientific_name="Pinus pinaster",
            
            # Allometric parameters
            height_dbh_a=1.4,
            height_dbh_b=0.8,
            volume_a=0.00012,
            volume_b=1.9,
            volume_c=1.1,
            
            # Physiological parameters
            alpha=0.060,
            y=0.48,
            sla=6.0,
            k=0.55,
            
            # Allocation parameters
            p_fs=0.20,
            p_r=0.35,
            
            # Environmental response
            temp_min=2.0,
            temp_opt=18.0,
            temp_max=40.0,
            precip_min=500.0,
            precip_opt=800.0,
            
            # Life cycle
            max_age=60.0,
            mortality_rate=0.025,
            seed_production_age=15.0,
            
            # Site requirements
            soil_fertility_response=0.6,
            drought_tolerance=0.9,
            frost_tolerance=0.4,
            
            # Model weights
            allometric_weight=0.5,
            process_weight=0.5
        )
        
        # Store species data
        self.species_data = {
            "corsican_pine": corsican_pine,
            "scots_pine": scots_pine,
            "maritime_pine": maritime_pine
        }
    
    def get_species_parameters(self, species_key: str) -> Optional[Dict[str, Any]]:
        """Get parameters for a specific species"""
        species = self.species_data.get(species_key.lower())
        if species:
            return asdict(species)
        return None
    
    def get_available_species(self) -> List[Dict[str, str]]:
        """Get list of available species"""
        return [
            {
                "key": key,
                "name": species.name,
                "scientific_name": species.scientific_name
            }
            for key, species in self.species_data.items()
        ]
    
    def add_species(self, key: str, parameters: SpeciesParameters):
        """Add a new species to the database"""
        self.species_data[key] = parameters
    
    def update_species_parameter(self, species_key: str, parameter: str, value: Any):
        """Update a specific parameter for a species"""
        if species_key in self.species_data:
            if hasattr(self.species_data[species_key], parameter):
                setattr(self.species_data[species_key], parameter, value)
                return True
        return False
    
    def save_to_file(self, filepath: str):
        """Save species parameters to JSON file"""
        data = {
            key: asdict(species) for key, species in self.species_data.items()
        }
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load_from_file(self, filepath: str):
        """Load species parameters from JSON file"""
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            self.species_data = {}
            for key, params in data.items():
                self.species_data[key] = SpeciesParameters(**params)
    
    def get_species_comparison(self) -> Dict[str, Any]:
        """Get comparative analysis of species parameters"""
        comparison = {
            "species_count": len(self.species_data),
            "parameters": {},
            "ranges": {}
        }
        
        # Collect parameter ranges
        numeric_params = [
            'max_age', 'mortality_rate', 'temp_opt', 'precip_opt',
            'alpha', 'drought_tolerance', 'frost_tolerance'
        ]
        
        for param in numeric_params:
            values = [getattr(species, param) for species in self.species_data.values()]
            comparison["ranges"][param] = {
                "min": min(values),
                "max": max(values),
                "mean": sum(values) / len(values)
            }
        
        return comparison
    
    def validate_parameters(self, species_key: str) -> Dict[str, Any]:
        """Validate species parameters for biological realism"""
        species = self.species_data.get(species_key)
        if not species:
            return {"valid": False, "errors": ["Species not found"]}
        
        errors = []
        warnings = []
        
        # Check temperature ranges
        if species.temp_min >= species.temp_opt:
            errors.append("Minimum temperature must be less than optimal temperature")
        
        if species.temp_opt >= species.temp_max:
            errors.append("Optimal temperature must be less than maximum temperature")
        
        # Check allocation parameters
        total_allocation = species.p_fs + species.p_r + 1.0  # 1.0 for stem
        if total_allocation > 1.5:
            warnings.append("High total allocation ratios may be unrealistic")
        
        # Check mortality rate
        if species.mortality_rate > 0.1:
            warnings.append("High mortality rate (>10% annually)")
        
        # Check age parameters
        if species.seed_production_age >= species.max_age:
            errors.append("Seed production age should be less than maximum age")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }
