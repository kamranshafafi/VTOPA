# VTOPA: Vision-Aided Traffic- and Obstacle-Aware UAV Positioning

Code for the paper

> K. Shafafi, M. Ricardo, and R. Campos, "Autonomous Vision-Aided UAV Positioning for Obstacle-Aware Wireless Connectivity," *IEEE Open Journal of Vehicular Technology*, vol. 7, pp. 857–870, 2026, doi: [10.1109/OJVT.2026.3668803](https://doi.org/10.1109/OJVT.2026.3668803).

It is also Chapter 4 of the Ph.D. thesis of K. Shafafi (University of Porto). Release `v1.0` is the version cited in the thesis.

## Table of Contents

1. [Overview](#overview)
2. [Project Architecture](#project-architecture)
3. [Complete Workflow](#complete-workflow)
4. [Module 1: UE_detect](#module-1-ue_detect)
   - [Overview](#overview-1)
   - [Project Structure](#project-structure)
   - [Features](#features)
   - [Requirements](#requirements)
   - [Input Files](#input-files)
   - [Usage Workflow](#usage-workflow)
   - [Output Files](#output-files)
5. [Module 2: PSO_Positioning](#module-2-pso_positioning)
   - [Overview](#overview-2)
   - [Project Structure](#project-structure-1)
   - [Features](#features-1)
   - [Input Dependencies](#input-dependencies)
   - [Usage Workflow](#usage-workflow-1)
   - [Output Files](#output-files-1)
   - [Key Algorithms](#key-algorithms)
6. [Module 3: ns-3_Evaluation](#module-3-ns-3_evaluation)
   - [Overview](#overview-3)
   - [Project Structure](#project-structure-2)
   - [Features](#features-2)
   - [Dependencies](#dependencies)
   - [Input Dependencies](#input-dependencies-1)
   - [Key Components](#key-components)
   - [Usage](#usage)
   - [Output Analysis](#output-analysis)
7. [Integration Workflow](#integration-workflow)
   - [Complete Pipeline Execution](#complete-pipeline-execution)
   - [Data Flow Between Modules](#data-flow-between-modules)
   - [Configuration Management](#configuration-management)
8. [Performance Optimization](#performance-optimization)
9. [Research Applications](#research-applications)
10. [Future Enhancements](#future-enhancements)
11. [Troubleshooting](#troubleshooting)
12. [Citation](#citation)
13. [License](#license)
14. [Contact](#contact)

## Overview

**VTOPA** (Vision-Aided Traffic- and Obstacle-Aware Positioning Algorithm) is a research framework for analyzing and optimizing UAV-based wireless communication systems in urban environments. The project provides an end-to-end pipeline from satellite imagery analysis to network performance evaluation, integrating computer vision, optimization algorithms, and network simulation capabilities.

## Project Architecture

```
VTOPA/
├── UE_detect/                    # Vehicle detection and environment mapping
├── PSO_Positioning/              # UAV positioning optimization
├── ns-3_Evaluation/              # Network performance simulation
└── README.md                     # This file
```

## Complete Workflow

```mermaid
graph TD
    A[Satellite Images] --> B[UE_detect]
    B --> C[Vehicle Detection]
    B --> D[Building Mapping]
    B --> E[Height Calculation]
    C --> F[Input.json]
    D --> F
    E --> F
    
    F --> G[PSO_Positioning]
    G --> H[Joint Area Calculation]
    G --> I[LoS Analysis]
    G --> J[PSO Optimization]
    H --> K[pso.json]
    I --> K
    J --> L[pso_results.json]
    
    F --> M[ns-3_Evaluation]
    L --> M
    M --> N[Network Simulation]
    M --> O[Performance Metrics]
    N --> P[Flow Monitor Results]
    O --> P
```

---

# Module 1: UE_detect

## Overview

The **UE_detect** module provides vehicle detection and environmental mapping from satellite imagery, creating simulation-ready 3D models with real-world coordinates.

## Project Structure

```
UE_detect/
├── ue_detection.py              # Main vehicle detection using Roboflow API
├── detect_rooftops.py           # Basic car visualization
├── detect_rooftops2.py          # Interactive building mapping tool
├── detect_rooftops3.py          # Enhanced coordinate visualization
├── height1.py                   # Multi-view building height calculator
├── height2.py                   # Height-labeled visualization generator
├── Input.py                     # Simulation input file generator
├── Image3.jpg                   # Input satellite image (required)
├── Image1.jpg, Image2.jpg, Image4.jpg  # Additional perspective images
└── [Generated Output Files]    # See Output Files section
```

## Features

### 🚗 Vehicle Detection
- Automated car detection from satellite imagery with a YOLOv8 model trained and hosted on Roboflow (project `satalite`, version 6)
- Bounding box extraction with corner coordinate calculation
- Confidence-based filtering and annotation
- Support for batch processing

### 🏢 Building Mapping
- Interactive polygon-based building annotation tool
- Manual rooftop boundary definition with mouse clicks
- Real-time visualization with building IDs
- Integration with existing vehicle detection data

### 📏 Height Estimation
- Multi-view building height calculation using edge detection
- Hough line detection for vertical structure identification
- Statistical analysis with median filtering to reduce outliers
- Cross-view measurement validation

### 🌐 Coordinate Transformation & Simulation Preparation
- Pixel-to-meter conversion using vehicle dimensions as reference (4.5m standard car length)
- Statistical analysis using median car lengths to establish accurate conversion ratios
- Real-world coordinate system mapping with 1-decimal precision
- 3D building model generation with calculated height data
- NS-3/OpenGym simulation configuration generation
- UE node positioning from vehicle center points
- Wireless network simulation parameter setup

## Requirements

### Dependencies
```python
opencv-python>=4.5.0
numpy>=1.21.0
json
pathlib
inference-sdk  # Roboflow API client
supervision    # Computer vision utilities
```

### Hardware Requirements
- Minimum 8GB RAM (recommended 16GB for large images)
- GPU support recommended for faster inference

### API Requirements
- Roboflow API key, read from the environment variable `ROBOFLOW_API_KEY` (`export ROBOFLOW_API_KEY=...`)
- Internet connection for model inference

## Input Files

### Required Files
- **`Image3.jpg`**: Primary satellite/aerial image for detection and mapping
- **Roboflow API Key**: set the environment variable `ROBOFLOW_API_KEY`

### Optional Files (for height calculation)
- **`Image1.jpg`**: Additional perspective view 1
- **`Image2.jpg`**: Additional perspective view 2  
- **`Image4.jpg`**: Additional perspective view 3

## Usage Workflow

### Step 1: Vehicle Detection
```bash
python ue_detection.py
```
**Output**: `car_positions.json`, annotated visualization

### Step 2: Basic Car Visualization (Optional)
```bash
python detect_rooftops.py
```
**Output**: `cars_visualization.jpg`

### Step 3: Interactive Building Mapping
```bash
python detect_rooftops2.py
```
**Instructions**:
- Click to mark building corners on the original image
- Click near the first point to close the polygon
- Press 's' to save coordinates and visualization
- Press 'r' to reset the last building
- Press 'q' to quit

**Output**: `building_car_coordinates.json`, `building_car_visualization.jpg`

### Step 4: Enhanced Coordinate Visualization
```bash
python detect_rooftops3.py
```
**Output**: `buildings_and_car_centers.jpg`

### Step 5: Building Height Calculation
```bash
python height1.py
```
**Requirements**: Image1.jpg, Image2.jpg, Image3.jpg, Image4.jpg
**Output**: `building_heights_multi_view.json`

### Step 6: Height-Labeled Visualization
```bash
python height2.py
```
**Output**: `buildings_labeled_with_heights.jpg`

### Step 7: Simulation Input Generation
```bash
python Input.py
```
**Features**:
- Converts pixel coordinates to meters using car dimensions as reference (4.5m car length)
- Calculates conversion ratio from median car lengths to avoid outliers
- Generates 3D building models with height data
- Creates UE node positions from car center points
- Outputs NS-3/OpenGym compatible simulation configuration
**Output**: `Input.json`

## Output Files

### Detection Results
- **`car_positions.json`**: Vehicle detection results with bounding box coordinates
- **`cars_visualization.jpg`**: Basic visualization of detected vehicles

### Building Mapping Results
- **`building_car_coordinates.json`**: Combined vehicle and building coordinate data
- **`building_car_visualization.jpg`**: Interactive mapping visualization
- **`buildings_and_car_centers.jpg`**: Enhanced visualization with coordinate annotations

### Height Analysis Results
- **`building_heights_multi_view.json`**: Statistical height analysis from multiple views
- **`buildings_labeled_with_heights.jpg`**: Top-view with height labels

### Simulation Input
- **`Input.json`**: Complete simulation configuration file with:
  - UE node positions (vehicles) in meters
  - 3D building models with real-world coordinates
  - Wireless simulation parameters (NS-3/OpenGym compatible)

---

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

# Module 3: ns-3_Evaluation

## Overview

The **ns-3_Evaluation** module provides comprehensive network performance simulation using the NS-3 framework, incorporating the optimized UAV positions and environmental models from previous modules.

## Project Structure

```
ns-3_Evaluation/
├── newsim.cc                    # Main simulation controller
├── simconf.cc                   # Configuration implementation  
├── simconf.h                    # Configuration header
├── simlogs.cc                   # Logging system implementation
├── simlogs.h                    # Logging system header
└── [Generated Output Files]    # Flow monitor results, throughput logs
```

## Features

### 📡 Advanced Wireless Simulation
- **IEEE 802.11ac/n Standards**: Complete WiFi protocol stack simulation
- **Multi-Node Communication**: UAV-to-UE communication modeling
- **Channel Models**: ITU-R 1411 LoS/NLoS propagation models
- **Power Control**: Dynamic transmission power adjustment based on link conditions

### 🏗️ 3D Environment Modeling
- **Building Integration**: Uses 3D building models from UE_detect
- **Mobility Models**: Supports constant and dynamic positioning
- **Channel Conditions**: Real-time LoS/NLoS determination
- **Propagation Loss**: Accurate path loss calculation with building obstruction

### 📊 Comprehensive Performance Analysis
- **Flow Monitor Integration**: Detailed packet-level statistics
- **Throughput Analysis**: Real-time and aggregate throughput calculation
- **Delay and Jitter Metrics**: Complete QoS performance assessment
- **Multi-Run Statistics**: Automated statistical analysis over multiple runs

## Dependencies

### NS-3 Modules Required
```cpp
#include <ns3/wifi-module.h>
#include <ns3/mobility-module.h>
#include <ns3/internet-module.h>
#include <ns3/buildings-module.h>
#include <ns3/flow-monitor-module.h>
#include <ns3/applications-module.h>
```

### External Libraries
- **nlohmann/json**: JSON configuration parsing
- **NS-3 Buildings Module**: 3D environment modeling
- **ITU-R Propagation Models**: Realistic channel modeling

## Input Dependencies

- **`input.json`** (from UE_detect): Complete simulation configuration
- **UAV Positions** (from PSO_Positioning): Optimized positioning results

## Key Components

### 1. Main Simulation Controller (`newsim.cc`)
- **Multi-Run Execution**: Automated execution of 30 simulation runs
- **Random Seed Management**: Ensures reproducible yet statistically valid results
- **Flow Monitor Integration**: Comprehensive network performance monitoring
- **Results Aggregation**: Statistical analysis across multiple runs

### 2. Configuration System (`simconf.cc/h`)
- **JSON Configuration Parsing**: Flexible parameter management
- **WiFi Parameter Configuration**: Channel, power, and protocol settings
- **Mobility Configuration**: UE and UAV positioning
- **Building Implementation**: 3D environment setup
- **Application Configuration**: Traffic generation and sinks

### 3. Advanced Features

#### LoS/NLoS Channel Modeling
```cpp
// Automatic LoS condition detection
std::vector<std::string> LoSList = ListOfLoS(config);

// Dynamic power adjustment based on channel conditions
for (size_t i = 0; i < LoSList.size(); ++i) {
    if (LoSList[i] == "0" && !allZero) {
        double txpower = defaultTxPower - NLoSLoss[i] + LoSLoss[i];
        SetTxPower(node->GetId(), txpower);
    }
}
```

#### Building-Aware Propagation
```cpp
// ITU-R 1411 models for realistic urban propagation
Ptr<ItuR1411LosPropagationLossModel> lossModelLoS;
Ptr<ItuR1411NlosOverRooftopPropagationLossModel> lossModelNLoS;
```

## Usage

### Compilation
```bash
# Copy ns-3_Evaluation/ to ns-3-dev/scratch/uav-dynamicandvision-positioning/, then in ns-3-dev/:
./ns3 configure --build-profile=optimized
./ns3 build
```

### Execution
```bash
# Run simulation with configuration (30 runs, seed 10 + run)
./ns3 run uav-dynamicandvision-positioning
```

## Output Analysis

### Flow Monitor Results
- **Per-Flow Statistics**: Individual UE performance metrics
- **Aggregate Statistics**: Overall network performance
- **Statistical Analysis**: Mean, variance, and confidence intervals

### Performance Metrics
- **Throughput**: Real-time and average data rates
- **Delay**: End-to-end packet delay analysis  
- **Jitter**: Delay variation measurements
- **Packet Loss**: Loss ratio and dropped packet analysis
- **Channel Utilization**: Efficiency metrics

### Output Files
- **`flow.xml`**: Detailed flow monitor results
- **`scratch/result`**: Throughput measurements
- **`scratch/DelayAgg`**: Aggregated delay statistics
- **Console Output**: Real-time performance monitoring

---

# Integration Workflow

## Complete Pipeline Execution

### Phase 1: Environment Preparation (UE_detect)
```bash
cd UE_detect/
python ue_detection.py          # Detect vehicles
python detect_rooftops2.py      # Map buildings interactively  
python height1.py               # Calculate building heights
python Input.py                 # Generate simulation input
```

### Phase 2: UAV Positioning (PSO_Positioning)
```bash
cd PSO_Positioning/
python dynamicps.py             # Calculate joint coverage areas
python pso.py                   # Optimize UAV positions
```

### Phase 3: Network Evaluation (ns-3_Evaluation)
```bash
cd ns-3-dev/                    # with ns-3_Evaluation/ in scratch/uav-dynamicandvision-positioning/
./ns3 run uav-dynamicandvision-positioning   # Run network simulation
```

## Data Flow Between Modules

1. **UE_detect → PSO_Positioning**
   - `Input.json`: UE positions, building models, simulation parameters
   - Real-world coordinates and 3D environment data

2. **PSO_Positioning → ns-3_Evaluation**
   - `pso_results.json`: Optimized UAV positions
   - LoS analysis results and coverage validation

3. **UE_detect → ns-3_Evaluation**
   - `Input.json`: Complete simulation configuration
   - Network parameters and node definitions

## Configuration Management

### Global Configuration (`Input.json`)
```json
{
    "configSim": {
        "mobilityModel": "const",
        "enableGym": true,
        "wifiStandard": "WIFI_STANDARD_80211ac",
        "trafficProtocol": "udp"
    },
    "defaultValues": {
        "channelBW": 160,
        "txpower": 20.0,
        "simDuration": 100
    },
    "UENodes": [...],
    "Buildings": [...]
}
```

## Performance Optimization

### Computational Efficiency
- **Multi-threading**: Parallel processing in PSO optimization
- **Memory Management**: Efficient data structure usage
- **Caching**: Intermediate result storage for faster recomputation

### Accuracy Enhancement
- **Statistical Validation**: Multiple simulation runs for statistical significance
- **Parameter Sensitivity**: Comprehensive parameter space exploration
- **Model Validation**: Cross-validation with real-world measurements

## Research Applications

### 5G/6G Network Planning
- Urban UAV deployment optimization
- Coverage and capacity planning
- Interference analysis and mitigation

### Emergency Response Systems
- Disaster area communication setup
- First responder network deployment
- Critical infrastructure protection

### Smart City Applications
- IoT device connectivity optimization
- Traffic monitoring and management
- Environmental sensing networks

## Future Enhancements

### Advanced AI Integration
- Deep learning for building detection automation
- Reinforcement learning for dynamic UAV positioning
- Machine learning for channel prediction

### Extended Simulation Capabilities
- Multi-UAV coordination and interference
- Mobility pattern integration
- Advanced propagation models

### Real-World Validation
- Hardware-in-the-loop testing
- Field measurement integration
- Performance benchmarking

## Troubleshooting

### Common Issues

1. **Memory limitations with large datasets**
   - Reduce image resolution in UE_detect
   - Limit PSO particle count
   - Use NS-3 memory optimization flags

2. **Convergence issues in PSO optimization**
   - Adjust particle count and iteration parameters
   - Validate input coordinate ranges
   - Check LoS validation accuracy

3. **NS-3 compilation errors**
   - Verify all required modules are enabled
   - Check compiler compatibility
   - Update NS-3 to supported version

## Citation

If you use this code, please cite:

```bibtex
@article{shafafi2026vtopa,
  author  = {Shafafi, Kamran and Ricardo, Manuel and Campos, Rui},
  journal = {IEEE Open Journal of Vehicular Technology},
  title   = {Autonomous Vision-Aided UAV Positioning for Obstacle-Aware Wireless Connectivity},
  year    = {2026},
  volume  = {7},
  pages   = {857--870},
  doi     = {10.1109/OJVT.2026.3668803}
}
```

## License

MIT License

Copyright (c) 2024-2026 Kamran Shafafi

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

### Third-Party Components

This project uses the following third-party components:

- **Roboflow API**: Licensed under Roboflow Terms of Service
- **OpenCV**: Licensed under Apache 2.0 License
- **NumPy**: Licensed under BSD License
- **NS-3 Network Simulator**: Licensed under GNU GPLv2
- **nlohmann/json**: Licensed under MIT License

### Research Use

For academic and research purposes, this software is provided under the MIT License.
Commercial use is permitted under the same license terms.

### Attribution

If you use this software in your research or commercial applications, please provide
appropriate attribution by citing the software and including a link to the original
repository.

## Contact

Kamran Shafafi, INESC TEC and Faculdade de Engenharia, Universidade do Porto — kamran.shafafi@inesctec.pt
