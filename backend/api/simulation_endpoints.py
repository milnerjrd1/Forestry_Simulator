"""
API endpoints for forest growth simulation operations.
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import pandas as pd
from datetime import datetime

from models.growth_models import GrowthSimulator
from models.species_parameters import SpeciesParameterManager
from models.climate_data import ClimateDataManager

router = APIRouter()

class SimulationRequest(BaseModel):
    species: str
    location: str
    initial_conditions: Dict[str, Any]
    simulation_years: int
    model_type: str = "hybrid"
    management_actions: Optional[List[Dict[str, Any]]] = None

class SimulationResponse(BaseModel):
    success: bool
    simulation_id: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class ScenarioComparison(BaseModel):
    scenarios: List[Dict[str, Any]]
    comparison_metrics: List[str] = ["volume", "biomass_stem", "height"]

# Initialize managers
species_manager = SpeciesParameterManager()
climate_manager = ClimateDataManager()

@router.post("/run", response_model=SimulationResponse)
async def run_simulation(request: SimulationRequest):
    """Run a comprehensive forest growth simulation"""
    try:
        # Validate species
        species_params = species_manager.get_species_parameters(request.species)
        if not species_params:
            raise HTTPException(status_code=404, detail=f"Species '{request.species}' not found")
        
        # Validate location
        climate_data = climate_manager.get_climate_data(request.location)
        if climate_data is None:
            raise HTTPException(status_code=404, detail=f"Climate data for '{request.location}' not found")
        
        # Initialize simulator
        simulator = GrowthSimulator(
            species_params=species_params,
            climate_data=climate_data,
            model_type=request.model_type
        )
        
        # Run simulation
        results = simulator.simulate(
            initial_conditions=request.initial_conditions,
            years=request.simulation_years
        )
        
        # Calculate summary statistics
        final_year_data = {
            "volume": results["volume"][-1],
            "biomass_total": results["biomass_stem"][-1] + results["biomass_foliage"][-1] + results["biomass_root"][-1],
            "height": results["mean_height"][-1],
            "dbh": results["mean_dbh"][-1],
            "stems_per_ha": results["stems_per_ha"][-1]
        }
        
        # Generate simulation ID
        simulation_id = f"sim_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        return SimulationResponse(
            success=True,
            simulation_id=simulation_id,
            data=results,
            message=f"Simulation completed successfully",
            metadata={
                "species": request.species,
                "location": request.location,
                "model_type": request.model_type,
                "simulation_years": request.simulation_years,
                "final_year": final_year_data
            }
        )
        
    except Exception as e:
        return SimulationResponse(
            success=False,
            message=f"Simulation failed: {str(e)}"
        )

@router.post("/compare-scenarios", response_model=Dict[str, Any])
async def compare_scenarios(comparison: ScenarioComparison):
    """Compare multiple simulation scenarios"""
    try:
        results = {}
        
        for i, scenario in enumerate(comparison.scenarios):
            # Run simulation for each scenario
            species_params = species_manager.get_species_parameters(scenario["species"])
            climate_data = climate_manager.get_climate_data(scenario["location"])
            
            if not species_params or climate_data is None:
                continue
            
            simulator = GrowthSimulator(
                species_params=species_params,
                climate_data=climate_data,
                model_type=scenario.get("model_type", "hybrid")
            )
            
            sim_results = simulator.simulate(
                initial_conditions=scenario["initial_conditions"],
                years=scenario["simulation_years"]
            )
            
            results[f"scenario_{i+1}"] = {
                "name": scenario.get("name", f"Scenario {i+1}"),
                "results": sim_results,
                "parameters": scenario
            }
        
        # Generate comparison metrics
        comparison_data = {}
        for metric in comparison.comparison_metrics:
            comparison_data[metric] = {}
            for scenario_key, scenario_data in results.items():
                if metric in scenario_data["results"]:
                    comparison_data[metric][scenario_key] = scenario_data["results"][metric]
        
        return {
            "success": True,
            "scenarios": results,
            "comparison": comparison_data,
            "summary": _generate_comparison_summary(results, comparison.comparison_metrics)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scenario comparison failed: {str(e)}")

@router.get("/yield-class/{species}/{location}")
async def calculate_yield_class(
    species: str, 
    location: str,
    age: int = Query(50, description="Age for yield class calculation")
):
    """Calculate yield class for a species at a location"""
    try:
        species_params = species_manager.get_species_parameters(species)
        climate_data = climate_manager.get_climate_data(location)
        
        if not species_params or climate_data is None:
            raise HTTPException(status_code=404, detail="Species or location not found")
        
        # Run simulation to calculate yield class
        simulator = GrowthSimulator(
            species_params=species_params,
            climate_data=climate_data,
            model_type="hybrid"
        )
        
        initial_conditions = {
            "age": 5,
            "stems_per_ha": 2500,
            "mean_height": 3.0,
            "mean_dbh": 5.0,
            "basal_area": 5.0,
            "volume": 10.0,
            "biomass_stem": 5.0,
            "biomass_foliage": 2.0,
            "biomass_root": 2.0,
            "leaf_area_index": 2.0
        }
        
        results = simulator.simulate(initial_conditions, age - 5)
        
        # Calculate yield class (m³/ha/year)
        final_volume = results["volume"][-1]
        yield_class = final_volume / age
        
        return {
            "species": species,
            "location": location,
            "age": age,
            "yield_class": round(yield_class, 1),
            "final_volume": round(final_volume, 1),
            "classification": _classify_yield_class(yield_class)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Yield class calculation failed: {str(e)}")

@router.get("/growth-projection/{species}/{location}")
async def get_growth_projection(
    species: str,
    location: str,
    years: int = Query(50, description="Projection years"),
    stems_per_ha: int = Query(2500, description="Initial stems per hectare")
):
    """Get detailed growth projection with confidence intervals"""
    try:
        species_params = species_manager.get_species_parameters(species)
        climate_data = climate_manager.get_climate_data(location)
        
        if not species_params or climate_data is None:
            raise HTTPException(status_code=404, detail="Species or location not found")
        
        # Run multiple simulations with parameter variation
        projections = []
        
        for variation in [-0.1, 0.0, 0.1]:  # ±10% parameter variation
            modified_params = species_params.copy()
            modified_params["alpha"] *= (1 + variation)
            
            simulator = GrowthSimulator(
                species_params=modified_params,
                climate_data=climate_data,
                model_type="hybrid"
            )
            
            initial_conditions = {
                "age": 5,
                "stems_per_ha": stems_per_ha,
                "mean_height": 3.0,
                "mean_dbh": 5.0,
                "basal_area": 5.0,
                "volume": 10.0,
                "biomass_stem": 5.0,
                "biomass_foliage": 2.0,
                "biomass_root": 2.0,
                "leaf_area_index": 2.0
            }
            
            results = simulator.simulate(initial_conditions, years)
            projections.append(results)
        
        # Calculate confidence intervals
        confidence_intervals = _calculate_confidence_intervals(projections)
        
        return {
            "species": species,
            "location": location,
            "projection_years": years,
            "mean_projection": projections[1],  # Base case
            "confidence_intervals": confidence_intervals,
            "management_recommendations": _generate_management_recommendations(projections[1], species_params)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Growth projection failed: {str(e)}")

def _generate_comparison_summary(results: Dict[str, Any], metrics: List[str]) -> Dict[str, Any]:
    """Generate summary statistics for scenario comparison"""
    summary = {}
    
    for metric in metrics:
        metric_values = []
        for scenario_data in results.values():
            if metric in scenario_data["results"]:
                final_value = scenario_data["results"][metric][-1]
                metric_values.append(final_value)
        
        if metric_values:
            summary[metric] = {
                "min": min(metric_values),
                "max": max(metric_values),
                "mean": sum(metric_values) / len(metric_values),
                "range": max(metric_values) - min(metric_values)
            }
    
    return summary

def _classify_yield_class(yield_class: float) -> str:
    """Classify yield class into categories"""
    if yield_class < 4:
        return "Low (YC < 4)"
    elif yield_class < 8:
        return "Moderate (YC 4-8)"
    elif yield_class < 12:
        return "Good (YC 8-12)"
    elif yield_class < 16:
        return "High (YC 12-16)"
    else:
        return "Excellent (YC > 16)"

def _calculate_confidence_intervals(projections: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calculate confidence intervals from multiple projections"""
    intervals = {}
    
    # Get common metrics
    metrics = projections[0].keys()
    
    for metric in metrics:
        if metric == "years":
            continue
            
        values_by_year = []
        for year_idx in range(len(projections[0][metric])):
            year_values = [proj[metric][year_idx] for proj in projections]
            values_by_year.append({
                "lower": min(year_values),
                "upper": max(year_values),
                "mean": sum(year_values) / len(year_values)
            })
        
        intervals[metric] = values_by_year
    
    return intervals

def _generate_management_recommendations(results: Dict[str, Any], species_params: Dict[str, Any]) -> List[str]:
    """Generate management recommendations based on growth projection"""
    recommendations = []
    
    # Check final volume
    final_volume = results["volume"][-1]
    if final_volume < 200:
        recommendations.append("Consider site preparation improvements or fertilization to increase productivity")
    
    # Check mortality
    initial_stems = results["stems_per_ha"][0]
    final_stems = results["stems_per_ha"][-1]
    mortality_rate = (initial_stems - final_stems) / initial_stems
    
    if mortality_rate > 0.5:
        recommendations.append("High mortality predicted - consider thinning regime to reduce competition")
    
    # Check height growth
    final_height = results["mean_height"][-1]
    if final_height < 15:
        recommendations.append("Limited height growth - assess site suitability and drainage")
    
    # Thinning recommendations
    max_basal_area = max(results["basal_area"])
    if max_basal_area > 45:
        recommendations.append("Plan thinning operations when basal area exceeds 35-40 m²/ha")
    
    return recommendations
