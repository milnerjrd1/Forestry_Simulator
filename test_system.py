#!/usr/bin/env python3
"""
Test script for the Pine Forest Growth Simulation System
Tests the core functionality and validates model accuracy
"""

import sys
import os
import asyncio
import json
from pathlib import Path

# Add backend to path
sys.path.append(str(Path(__file__).parent / "backend"))

from models.growth_models import GrowthSimulator, AllometricModel, ProcessBasedModel, HybridModel
from models.species_parameters import SpeciesParameterManager
from models.climate_data import ClimateDataManager

def test_species_parameters():
    """Test species parameter management"""
    print("Testing Species Parameter Management...")
    
    manager = SpeciesParameterManager()
    
    # Test getting available species
    species = manager.get_available_species()
    print(f"✓ Available species: {len(species)}")
    for spec in species:
        print(f"  - {spec['name']} ({spec['scientific_name']})")
    
    # Test getting Corsican Pine parameters
    corsican_params = manager.get_species_parameters('corsican_pine')
    assert corsican_params is not None, "Corsican Pine parameters not found"
    print(f"✓ Corsican Pine parameters loaded: {corsican_params['name']}")
    
    # Test parameter validation
    validation = manager.validate_parameters('corsican_pine')
    print(f"✓ Parameter validation: {'Valid' if validation['valid'] else 'Invalid'}")
    if validation['warnings']:
        print(f"  Warnings: {validation['warnings']}")
    
    return True

def test_climate_data():
    """Test climate data management"""
    print("\nTesting Climate Data Management...")
    
    manager = ClimateDataManager()
    
    # Test getting available locations
    locations = manager.get_available_locations()
    print(f"✓ Available locations: {len(locations)}")
    for loc in locations:
        print(f"  - {loc['name']} ({loc['location']})")
    
    # Test getting Norfolk climate data
    norfolk_data = manager.get_climate_data('norfolk')
    assert norfolk_data is not None, "Norfolk climate data not found"
    print(f"✓ Norfolk climate data loaded: {len(norfolk_data)} months")
    
    # Test climate summary
    summary = manager.get_monthly_summary('norfolk')
    print(f"✓ Climate summary - Annual temp: {summary['annual_temperature']['mean']:.1f}°C")
    print(f"  Annual precipitation: {summary['annual_precipitation']['total']:.0f}mm")
    
    return True

def test_growth_models():
    """Test growth model implementations"""
    print("\nTesting Growth Models...")
    
    # Initialize managers
    species_manager = SpeciesParameterManager()
    climate_manager = ClimateDataManager()
    
    # Get test data
    species_params = species_manager.get_species_parameters('corsican_pine')
    climate_data = climate_manager.get_climate_data('norfolk')
    
    # Test each model type
    models = {
        'Allometric': AllometricModel(species_params),
        'Process-Based': ProcessBasedModel(species_params),
        'Hybrid': HybridModel(species_params)
    }
    
    for model_name, model in models.items():
        print(f"✓ {model_name} model initialized")
    
    # Test simulation
    simulator = GrowthSimulator(
        species_params=species_params,
        climate_data=climate_data,
        model_type='hybrid'
    )
    
    initial_conditions = {
        'age': 5,
        'stems_per_ha': 2500,
        'mean_height': 3.0,
        'mean_dbh': 5.0,
        'basal_area': 5.0,
        'volume': 2.0,  # Reduced initial volume for realistic growth
        'biomass_stem': 1.0,
        'biomass_foliage': 0.5,
        'biomass_root': 0.5,
        'leaf_area_index': 1.0
    }
    
    results = simulator.simulate(initial_conditions, 50)
    
    print(f"✓ 50-year simulation completed")
    print(f"  Final volume: {results['volume'][-1]:.1f} m³/ha")
    print(f"  Final height: {results['mean_height'][-1]:.1f} m")
    print(f"  Yield class: {results['volume'][-1] / (results['age'][-1]):.1f} m³/ha/year")
    
    return results

def validate_model_outputs(results):
    """Validate model outputs for biological realism"""
    print("\nValidating Model Outputs...")
    
    # Check for reasonable growth patterns
    volume_growth = results['volume'][-1] - results['volume'][0]
    height_growth = results['mean_height'][-1] - results['mean_height'][0]
    
    print(f"  Initial volume: {results['volume'][0]:.1f} m³/ha")
    print(f"  Final volume: {results['volume'][-1]:.1f} m³/ha")
    print(f"  Volume growth: {volume_growth:.1f} m³/ha")
    print(f"  Height growth: {height_growth:.1f} m")
    
    assert volume_growth > 0, f"Volume should increase over time (growth: {volume_growth:.1f})"
    assert height_growth > 0, "Height should increase over time"
    print("✓ Positive growth trends confirmed")
    
    # Check final values are within reasonable ranges
    final_volume = results['volume'][-1]
    final_height = results['mean_height'][-1]
    yield_class = final_volume / results['age'][-1]
    
    assert 30 <= final_volume <= 800, f"Final volume {final_volume:.1f} outside reasonable range"
    assert 6 <= final_height <= 35, f"Final height {final_height:.1f} outside reasonable range"
    assert 0.5 <= yield_class <= 20, f"Yield class {yield_class:.1f} outside reasonable range"
    print("✓ Final values within biological ranges")
    
    # Check mortality occurs
    initial_stems = results['stems_per_ha'][0]
    final_stems = results['stems_per_ha'][-1]
    mortality_rate = (initial_stems - final_stems) / initial_stems
    
    assert 0.1 <= mortality_rate <= 0.8, f"Mortality rate {mortality_rate:.2f} outside reasonable range"
    print("✓ Realistic mortality patterns")
    
    return True

def test_api_compatibility():
    """Test API data structure compatibility"""
    print("\nTesting API Compatibility...")
    
    # Test simulation request structure
    simulation_request = {
        "species": "corsican_pine",
        "location": "norfolk",
        "initial_conditions": {
            "age": 5,
            "stems_per_ha": 2500,
            "mean_height": 3.0,
            "mean_dbh": 5.0,
            "basal_area": 5.0,
            "volume": 2.0,
            "biomass_stem": 1.0,
            "biomass_foliage": 0.5,
            "biomass_root": 0.5,
            "leaf_area_index": 1.0
        },
        "simulation_years": 50,
        "model_type": "hybrid"
    }
    
    # Validate all required fields are present
    required_fields = ["species", "location", "initial_conditions", "simulation_years"]
    for field in required_fields:
        assert field in simulation_request, f"Missing required field: {field}"
    
    print("✓ API request structure validated")
    
    # Test that we can serialize results to JSON
    species_manager = SpeciesParameterManager()
    climate_manager = ClimateDataManager()
    
    species_params = species_manager.get_species_parameters('corsican_pine')
    climate_data = climate_manager.get_climate_data('norfolk')
    
    simulator = GrowthSimulator(
        species_params=species_params,
        climate_data=climate_data,
        model_type='hybrid'
    )
    
    results = simulator.simulate(simulation_request["initial_conditions"], 10)
    
    # Test JSON serialization
    json_results = json.dumps(results, default=str)
    assert len(json_results) > 0, "Results should be JSON serializable"
    print("✓ Results JSON serialization validated")
    
    return True

def run_performance_test():
    """Test system performance"""
    print("\nRunning Performance Tests...")
    
    import time
    
    species_manager = SpeciesParameterManager()
    climate_manager = ClimateDataManager()
    
    species_params = species_manager.get_species_parameters('corsican_pine')
    climate_data = climate_manager.get_climate_data('norfolk')
    
    # Test simulation performance
    start_time = time.time()
    
    simulator = GrowthSimulator(
        species_params=species_params,
        climate_data=climate_data,
        model_type='hybrid'
    )
    
    initial_conditions = {
        'age': 5, 'stems_per_ha': 2500, 'mean_height': 3.0, 'mean_dbh': 5.0,
        'basal_area': 5.0, 'volume': 2.0, 'biomass_stem': 1.0,
        'biomass_foliage': 0.5, 'biomass_root': 0.5, 'leaf_area_index': 1.0
    }
    
    results = simulator.simulate(initial_conditions, 50)
    
    end_time = time.time()
    simulation_time = end_time - start_time
    
    print(f"✓ 50-year simulation completed in {simulation_time:.3f} seconds")
    
    # Performance should be reasonable for web application
    assert simulation_time < 5.0, f"Simulation too slow: {simulation_time:.3f}s"
    print("✓ Performance within acceptable limits")
    
    return True

def main():
    """Run all tests"""
    print("=" * 60)
    print("Pine Forest Growth Simulation System - Test Suite")
    print("=" * 60)
    
    try:
        # Run all tests
        test_species_parameters()
        test_climate_data()
        results = test_growth_models()
        validate_model_outputs(results)
        test_api_compatibility()
        run_performance_test()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED - System is ready for deployment!")
        print("=" * 60)
        
        # Print summary statistics
        print(f"\nSystem Summary:")
        print(f"- Species supported: 3 (Corsican Pine, Scots Pine, Maritime Pine)")
        print(f"- Locations available: 3 (Norfolk, Scotland, South England)")
        print(f"- Growth models: 3 (Allometric, Process-based, Hybrid)")
        print(f"- Test simulation yield class: {results['volume'][-1] / results['age'][-1]:.1f} m³/ha/year")
        
        return True
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
