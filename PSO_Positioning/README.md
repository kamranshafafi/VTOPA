# Module 2: PSO_Positioning

## Overview

The **PSO_Positioning** module uses the environmental data from UE_detect to find optimal UAV positions that maintain Line-of-Sight (LoS) connectivity with target User Equipment (UE) while considering building obstructions.

## Project Structure

```
PSO_Positioning/
├── dynamicps.py                 # Joint coverage area calculation
├── los_checker.py               # Line-of-Sight validation
├── pso.py                       # Particle Swarm Optimization engine
├── test_los.py                  # LoS testing utility
└── [Generated Output Files]    # pso.json, pso_results.json
```

## Features

### 🎯 Joint Coverage Area Analysis
- **WiFi Coverage Modeling**: Calculates coverage radii based on SNR, transmission power, and frequency
- **Sphere Intersection Detection**: Uses spherical coordinate search to find overlapping coverage areas
- **Multi-UE Optimization**: Finds joint areas that can serve multiple UEs simultaneously
- **Combination Analysis**: Determines optimal area combinations to cover all UEs

### 👁️ Line-of-Sight Validation
- **3D Ray-Casting**: Advanced geometric algorithms for LoS determination
- **Building Obstruction Analysis**: Considers building height, footprint, and geometry
- **Polygon Intersection**: Ray-polygon intersection detection for accurate blockage assessment
- **Real-time Validation**: Integrates with optimization for dynamic LoS checking

### 🔍 PSO Optimization Engine
- **Multi-Objective Optimization**: Balances LoS coverage and distance minimization
- **Particle Swarm Intelligence**: Efficient search through candidate position space
- **Constraint Handling**: Respects altitude limits and boundary conditions
- **Statistical Analysis**: Provides comprehensive results ranking and analysis

## Input Dependencies

- **`Input.json`** (from UE_detect): Contains UE positions, building models, and simulation parameters

## Usage Workflow

### Step 1: Joint Area Calculation
```bash
python dynamicps.py
```
**Purpose**: Calculate all possible joint coverage areas
**Features**:
- Processes WiFi frequency and coverage parameters
- Finds sphere intersections for UE coverage areas
- Generates candidate UAV positions in joint areas
- Optimizes area combinations to cover all UEs
**Output**: `pso.json` with candidate positions

### Step 2: LoS Validation Testing (Optional)
```bash
python test_los.py
```
**Purpose**: Test LoS conditions for various UAV positions
**Output**: Console debugging information

### Step 3: PSO Optimization
```bash
python pso.py
```
**Purpose**: Find optimal UAV positions with full LoS coverage
**Features**:
- Uses positions from `pso.json` as search space
- Integrates LoS validation for fitness evaluation
- Finds positions maintaining LoS with all target UEs
- Ranks results by average distance to UEs
- Generates 2D visualization of results
**Output**: `pso_results.json`, 2D visualization plot

## Output Files

### Intermediate Results
- **`pso.json`**: Joint coverage areas with candidate UAV positions
```json
{
    "joint_area_1": {
        "ues_involved": [1, 2, 3],
        "number_of_points": 150,
        "positions": [
            {"x": 45.2, "y": 67.8, "z": 25.0},
            ...
        ]
    }
}
```

### Final Results
- **`pso_results.json`**: Optimized UAV positions with performance metrics
```json
{
    "joint_area_1": {
        "target_ues": [1, 2, 3],
        "positions_found": 12,
        "good_positions": [
            {
                "position": {"x": 45.2, "y": 67.8, "z": 25.0},
                "los_count": 3,
                "avg_distance": 45.7
            }
        ]
    }
}
```

## Key Algorithms

### Coverage Radius Calculation
```python
def calculate_radius(snr, pt, frequency, pn):
    power = (pt - snr - 20*log10(frequency) - 20*log10(4π/c) - pn) / 20
    return 10^power
```

### LoS Validation
- **Ray-Polygon Intersection**: Determines if UAV-UE line intersects building footprint
- **Height Consideration**: Validates if intersection occurs below building height
- **3D Geometric Analysis**: Complete spatial relationship assessment

---

---

Previous stage: [`UE_detect`](../UE_detect). Next stage: [`ns-3_Evaluation`](../ns-3_Evaluation). Project overview: [VTOPA README](../README.md).
