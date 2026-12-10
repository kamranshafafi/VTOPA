# VTOPA: Vision-Aided Traffic- and Obstacle-Aware UAV Positioning

Code for the paper

> K. Shafafi, M. Ricardo, and R. Campos, "Autonomous Vision-Aided UAV Positioning for Obstacle-Aware Wireless Connectivity," *IEEE Open Journal of Vehicular Technology*, vol. 7, pp. 857–870, 2026, doi: [10.1109/OJVT.2026.3668803](https://doi.org/10.1109/OJVT.2026.3668803).

It is also Chapter 4 of the Ph.D. thesis of K. Shafafi (University of Porto). Release `v1.0` is the version cited in the thesis.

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

## Module documentation

Each stage has its own documentation:

| Stage | Folder | What it does |
|---|---|---|
| 1 | [`UE_detect/`](UE_detect) | Vehicle and rooftop detection from satellite imagery (YOLOv8, Roboflow), building height estimation, environment mapping |
| 2 | [`PSO_Positioning/`](PSO_Positioning) | UAV position search with particle swarm optimization under line-of-sight constraints |
| 3 | [`ns-3_Evaluation/`](ns-3_Evaluation) | Packet-level throughput evaluation of the resulting positions in ns-3 |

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

MIT — see [LICENSE](LICENSE).

Third-party components: Roboflow (Roboflow Terms of Service), OpenCV (Apache 2.0),
NumPy (BSD), ns-3 (GNU GPLv2), nlohmann/json (MIT).

## Contact

Kamran Shafafi, INESC TEC and Faculdade de Engenharia, Universidade do Porto — kamran.shafafi@inesctec.pt
