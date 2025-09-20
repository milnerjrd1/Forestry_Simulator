"""
API endpoints for species parameter management.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Any, Optional

from models.species_parameters import SpeciesParameterManager, SpeciesParameters

router = APIRouter()

class SpeciesParameterUpdate(BaseModel):
    parameter: str
    value: Any

class SpeciesResponse(BaseModel):
    success: bool
    data: Optional[Dict[str, Any]] = None
    message: Optional[str] = None

# Initialize manager
species_manager = SpeciesParameterManager()

@router.get("/list")
async def get_species_list():
    """Get list of all available species"""
    try:
        species_list = species_manager.get_available_species()
        return {
            "success": True,
            "data": species_list,
            "count": len(species_list)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve species list: {str(e)}")

@router.get("/{species_key}")
async def get_species_parameters(species_key: str):
    """Get detailed parameters for a specific species"""
    try:
        parameters = species_manager.get_species_parameters(species_key)
        if not parameters:
            raise HTTPException(status_code=404, detail=f"Species '{species_key}' not found")
        
        return {
            "success": True,
            "data": parameters,
            "species_key": species_key
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve species parameters: {str(e)}")

@router.get("/{species_key}/validation")
async def validate_species_parameters(species_key: str):
    """Validate species parameters for biological realism"""
    try:
        validation_result = species_manager.validate_parameters(species_key)
        if not validation_result:
            raise HTTPException(status_code=404, detail=f"Species '{species_key}' not found")
        
        return {
            "success": True,
            "data": validation_result,
            "species_key": species_key
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parameter validation failed: {str(e)}")

@router.put("/{species_key}/parameter")
async def update_species_parameter(species_key: str, update: SpeciesParameterUpdate):
    """Update a specific parameter for a species"""
    try:
        success = species_manager.update_species_parameter(
            species_key, 
            update.parameter, 
            update.value
        )
        
        if not success:
            raise HTTPException(
                status_code=404, 
                detail=f"Species '{species_key}' or parameter '{update.parameter}' not found"
            )
        
        # Validate after update
        validation = species_manager.validate_parameters(species_key)
        
        return {
            "success": True,
            "message": f"Parameter '{update.parameter}' updated successfully",
            "validation": validation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parameter update failed: {str(e)}")

@router.get("/comparison/all")
async def get_species_comparison():
    """Get comparative analysis of all species parameters"""
    try:
        comparison = species_manager.get_species_comparison()
        return {
            "success": True,
            "data": comparison
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Species comparison failed: {str(e)}")

@router.get("/{species_key}/growth-characteristics")
async def get_growth_characteristics(species_key: str):
    """Get growth characteristics summary for a species"""
    try:
        parameters = species_manager.get_species_parameters(species_key)
        if not parameters:
            raise HTTPException(status_code=404, detail=f"Species '{species_key}' not found")
        
        characteristics = {
            "species_info": {
                "name": parameters["name"],
                "scientific_name": parameters["scientific_name"]
            },
            "growth_potential": {
                "max_age": parameters["max_age"],
                "yield_potential": "High" if parameters["alpha"] > 0.055 else "Moderate" if parameters["alpha"] > 0.045 else "Low",
                "growth_rate": "Fast" if parameters["mortality_rate"] < 0.02 else "Moderate" if parameters["mortality_rate"] < 0.03 else "Slow"
            },
            "environmental_requirements": {
                "temperature_range": f"{parameters['temp_min']}°C to {parameters['temp_max']}°C",
                "optimal_temperature": f"{parameters['temp_opt']}°C",
                "minimum_precipitation": f"{parameters['precip_min']}mm/year",
                "optimal_precipitation": f"{parameters['precip_opt']}mm/year"
            },
            "site_adaptability": {
                "drought_tolerance": _tolerance_description(parameters["drought_tolerance"]),
                "frost_tolerance": _tolerance_description(parameters["frost_tolerance"]),
                "soil_fertility_response": _response_description(parameters["soil_fertility_response"])
            },
            "management_considerations": {
                "seed_production_age": f"{parameters['seed_production_age']} years",
                "recommended_rotation": f"{int(parameters['max_age'] * 0.8)}-{parameters['max_age']} years",
                "thinning_response": "Good" if parameters["p_fs"] < 0.3 else "Moderate"
            }
        }
        
        return {
            "success": True,
            "data": characteristics,
            "species_key": species_key
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get growth characteristics: {str(e)}")

def _tolerance_description(value: float) -> str:
    """Convert tolerance value to description"""
    if value >= 0.8:
        return "High"
    elif value >= 0.6:
        return "Moderate"
    elif value >= 0.4:
        return "Low"
    else:
        return "Very Low"

def _response_description(value: float) -> str:
    """Convert response value to description"""
    if value >= 0.8:
        return "High Response"
    elif value >= 0.6:
        return "Moderate Response"
    elif value >= 0.4:
        return "Low Response"
    else:
        return "Minimal Response"
