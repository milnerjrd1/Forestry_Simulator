from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn
import numpy as np
import pandas as pd
from datetime import datetime, date
import json

from models.growth_models import (
    AllometricModel, 
    ProcessBasedModel, 
    HybridModel,
    GrowthSimulator
)
from models.species_parameters import SpeciesParameterManager
from models.climate_data import ClimateDataManager
from api.simulation_endpoints import router as simulation_router
from api.species_endpoints import router as species_router
from api.climate_endpoints import router as climate_router

app = FastAPI(
    title="Pine Forest Growth Simulation API",
    description="A comprehensive API for simulating pine forest growth using multiple modeling approaches",
    version="1.0.0"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(simulation_router, prefix="/api/v1/simulation", tags=["simulation"])
app.include_router(species_router, prefix="/api/v1/species", tags=["species"])
app.include_router(climate_router, prefix="/api/v1/climate", tags=["climate"])

# Initialize managers
species_manager = SpeciesParameterManager()
climate_manager = ClimateDataManager()

class SimulationRequest(BaseModel):
    species: str
    location: str
    initial_conditions: Dict[str, Any]
    simulation_years: int
    model_type: str = "hybrid"  # allometric, process_based, hybrid

class SimulationResponse(BaseModel):
    success: bool
    data: Optional[Dict[str, Any]] = None
    message: Optional[str] = None

@app.get("/")
async def root():
    return {
        "message": "Pine Forest Growth Simulation API",
        "version": "1.0.0",
        "documentation": "/docs",
        "status": "operational"
    }

@app.get("/api/v1/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "growth_models": "operational",
            "species_data": "operational",
            "climate_data": "operational"
        }
    }

@app.post("/api/v1/simulate", response_model=SimulationResponse)
async def run_simulation(request: SimulationRequest):
    """
    Run a forest growth simulation with specified parameters
    """
    try:
        # Get species parameters
        species_params = species_manager.get_species_parameters(request.species)
        if not species_params:
            raise HTTPException(status_code=404, detail=f"Species '{request.species}' not found")
        
        # Get climate data
        climate_data = climate_manager.get_climate_data(request.location)
        if climate_data is None:
            raise HTTPException(status_code=404, detail=f"Climate data for '{request.location}' not found")
        
        # Initialize growth simulator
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
        
        return SimulationResponse(
            success=True,
            data=results,
            message=f"Simulation completed successfully for {request.species} in {request.location}"
        )
        
    except Exception as e:
        return SimulationResponse(
            success=False,
            message=f"Simulation failed: {str(e)}"
        )

@app.get("/api/v1/species/available")
async def get_available_species():
    """Get list of available species for simulation"""
    return species_manager.get_available_species()

@app.get("/api/v1/locations/available")
async def get_available_locations():
    """Get list of available climate locations"""
    return climate_manager.get_available_locations()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
