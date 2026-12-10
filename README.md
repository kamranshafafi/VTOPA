# VTOPA — from a satellite image to a placement decision

Reads an environment it has never seen from satellite imagery, works out where the users and the
obstacles are, decides where to place an aerial asset, and then measures what that placement
actually delivers. End to end, with no hand-specified map.

## The problem

Placement methods normally assume you already have the environment: where users are, where buildings
stand, how tall they are. In a new location — after an incident, at a temporary site, in a city
nobody has surveyed — you do not have that, and surveying it takes longer than the deployment is
worth.

If the environment can be read from imagery that already exists, the placement decision becomes
possible on arrival rather than after a survey.

## Approach

Three stages, each usable on its own.

**Detect the environment.** YOLOv8 finds vehicles in satellite imagery to stand in for user
positions, and detects rooftops. Building heights are estimated from shadow geometry. The result is
a machine-readable map of users and obstacles.

**Place the asset.** Particle swarm optimization searches candidate positions, keeping only those
with line of sight to the required number of users given the building geometry just derived.

**Measure it.** The chosen position is evaluated in ns-3.38 as a working network, with per-user
throughput and flow statistics, so the prediction can be checked against delivered performance.

## Results

Each stage writes its output as JSON, so a run can be inspected at every step: detected users and
buildings, the candidate regions, the positions found with their line-of-sight counts and mean
distances, and the final network measurements. Scenarios vary user density, building layout and
service requirements.

Related work in this repository family: [TOPA](https://github.com/kamranshafafi/TOPA) solves the
same placement analytically with a hand-specified obstacle;
[EMTAD](https://github.com/kamranshafafi/EMTAD) decides how many assets are needed;
[TAPRA](https://github.com/kamranshafafi/TAPRA) adds moving users and repeated decisions under a
deadline.

---

## Module documentation

Each stage has its own documentation:

| Stage | Folder | What it does |
|---|---|---|
| 1 | [`UE_detect/`](UE_detect) | Vehicle and rooftop detection from satellite imagery (YOLOv8, Roboflow), building height estimation, environment mapping |
| 2 | [`PSO_Positioning/`](PSO_Positioning) | UAV position search with particle swarm optimization under line-of-sight constraints |
| 3 | [`ns-3_Evaluation/`](ns-3_Evaluation) | Packet-level throughput evaluation of the resulting positions in ns-3 |

## Running it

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

## Stack

Python, YOLOv8, OpenCV, Roboflow, NumPy, particle swarm optimization, ns-3.38, C++.

## Reference

The method is published, peer-reviewed, in *IEEE Open Journal of Vehicular Technology*
([DOI](https://doi.org/10.1109/OJVT.2026.3668803)).

## License

MIT — see [LICENSE](LICENSE).

Third-party components: Roboflow (Roboflow Terms of Service), OpenCV (Apache 2.0),
NumPy (BSD), ns-3 (GNU GPLv2), nlohmann/json (MIT).

## Contact

Kamran Shafafi — [kamranshafafi.github.io/kamranshafafi](https://kamranshafafi.github.io/kamranshafafi/)
