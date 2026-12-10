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

---

Previous stage: [`PSO_Positioning`](../PSO_Positioning). Project overview: [VTOPA README](../README.md).
