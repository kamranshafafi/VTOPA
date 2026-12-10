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

---

Next stage: [`PSO_Positioning`](../PSO_Positioning). Project overview: [VTOPA README](../README.md).
