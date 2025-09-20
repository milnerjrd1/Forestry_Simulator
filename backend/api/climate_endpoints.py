"""
API endpoints for climate data management.
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Dict, List, Any, Optional

from models.climate_data import ClimateDataManager

router = APIRouter()

class ClimateResponse(BaseModel):
    success: bool
    data: Optional[Dict[str, Any]] = None
    message: Optional[str] = None

# Initialize manager
climate_manager = ClimateDataManager()

@router.get("/locations")
async def get_available_locations():
    """Get list of all available climate locations"""
    try:
        locations = climate_manager.get_available_locations()
        return {
            "success": True,
            "data": locations,
            "count": len(locations)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve locations: {str(e)}")

@router.get("/{location}")
async def get_climate_data(location: str):
    """Get climate data for a specific location"""
    try:
        data = climate_manager.get_climate_data(location)
        station = climate_manager.get_station_info(location)
        
        if data is None or station is None:
            raise HTTPException(status_code=404, detail=f"Climate data for '{location}' not found")
        
        return {
            "success": True,
            "data": {
                "station_info": {
                    "name": station.name,
                    "location": station.location,
                    "latitude": station.latitude,
                    "longitude": station.longitude,
                    "elevation": station.elevation,
                    "data_period": station.data_period
                },
                "monthly_data": data.to_dict('records')
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve climate data: {str(e)}")

@router.get("/{location}/summary")
async def get_climate_summary(location: str):
    """Get climate summary statistics for a location"""
    try:
        summary = climate_manager.get_monthly_summary(location)
        if not summary:
            raise HTTPException(status_code=404, detail=f"Climate data for '{location}' not found")
        
        # Convert numpy types to Python native types for JSON serialization
        def convert_numpy_types(obj):
            if hasattr(obj, 'item'):  # numpy scalar
                return obj.item()
            elif isinstance(obj, dict):
                return {k: convert_numpy_types(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy_types(item) for item in obj]
            return obj
        
        return {
            "success": True,
            "data": convert_numpy_types(summary)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate climate summary: {str(e)}")

@router.get("/{location}/suitability/{species}")
async def assess_climate_suitability(location: str, species: str):
    """Assess climate suitability for a species at a location"""
    try:
        from models.species_parameters import SpeciesParameterManager
        species_manager = SpeciesParameterManager()
        
        species_params = species_manager.get_species_parameters(species)
        if not species_params:
            raise HTTPException(status_code=404, detail=f"Species '{species}' not found")
        
        suitability = climate_manager.get_climate_suitability(location, species_params)
        
        return {
            "success": True,
            "data": suitability,
            "location": location,
            "species": species
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Climate suitability assessment failed: {str(e)}")

@router.get("/{location}/growing-season")
async def get_growing_season_analysis(location: str):
    """Get detailed growing season analysis for a location"""
    try:
        data = climate_manager.get_climate_data(location)
        if data is None:
            raise HTTPException(status_code=404, detail=f"Climate data for '{location}' not found")
        
        # Calculate growing season metrics
        growing_months = data[data['temperature'] > 5.0]
        frost_free_months = data[data['frost_days'] == 0]
        
        analysis = {
            "growing_season_length": int(len(growing_months)),
            "frost_free_period": int(len(frost_free_months)),
            "total_growing_degree_days": float(data['growing_degree_days'].sum()),
            "peak_growth_months": data.nlargest(3, 'growing_degree_days')[['month', 'temperature', 'growing_degree_days']].to_dict('records'),
            "water_stress_risk": {
                "dry_months": int(len(data[data['precipitation'] < 30])),
                "driest_month": int(data.loc[data['precipitation'].idxmin(), 'month']),
                "wettest_month": int(data.loc[data['precipitation'].idxmax(), 'month'])
            },
            "temperature_extremes": {
                "coldest_month": int(data.loc[data['temperature'].idxmin(), 'month']),
                "warmest_month": int(data.loc[data['temperature'].idxmax(), 'month']),
                "annual_range": float(data['temperature'].max() - data['temperature'].min())
            }
        }
        
        # Convert numpy types in peak_growth_months
        for month_data in analysis["peak_growth_months"]:
            for key, value in month_data.items():
                if hasattr(value, 'item'):
                    month_data[key] = value.item()
        
        return {
            "success": True,
            "data": analysis,
            "location": location
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Growing season analysis failed: {str(e)}")

@router.get("/compare/locations")
async def compare_climate_locations(
    locations: str = Query(..., description="Comma-separated list of locations to compare")
):
    """Compare climate conditions across multiple locations"""
    try:
        location_list = [loc.strip() for loc in locations.split(',')]
        comparison_data = {}
        
        for location in location_list:
            summary = climate_manager.get_monthly_summary(location)
            if summary:
                comparison_data[location] = summary
        
        if not comparison_data:
            raise HTTPException(status_code=404, detail="No valid locations found for comparison")
        
        # Generate comparative metrics
        metrics_comparison = {}
        for metric in ['annual_temperature', 'annual_precipitation']:
            metrics_comparison[metric] = {}
            for location, data in comparison_data.items():
                if metric in data:
                    metrics_comparison[metric][location] = data[metric]
        
        return {
            "success": True,
            "data": {
                "locations": comparison_data,
                "comparison": metrics_comparison,
                "recommendations": _generate_location_recommendations(comparison_data)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Location comparison failed: {str(e)}")

def _generate_location_recommendations(comparison_data: Dict[str, Any]) -> Dict[str, List[str]]:
    """Generate recommendations for each location based on climate comparison"""
    recommendations = {}
    
    for location, data in comparison_data.items():
        location_recs = []
        
        # Temperature recommendations
        mean_temp = data['annual_temperature']['mean']
        if mean_temp < 8:
            location_recs.append("Consider cold-hardy species due to low average temperatures")
        elif mean_temp > 15:
            location_recs.append("Suitable for warm-climate species, monitor for heat stress")
        
        # Precipitation recommendations
        annual_precip = data['annual_precipitation']['total']
        if annual_precip < 500:
            location_recs.append("Low precipitation - consider drought-tolerant species and irrigation")
        elif annual_precip > 1000:
            location_recs.append("High precipitation - ensure good drainage and disease monitoring")
        
        # Growing season recommendations
        if 'growing_season' in data:
            gdd = data['growing_season']['total_gdd']
            if gdd < 1000:
                location_recs.append("Short growing season - select fast-growing species")
            elif gdd > 2000:
                location_recs.append("Long growing season - opportunity for high productivity")
        
        recommendations[location] = location_recs
    
    return recommendations
