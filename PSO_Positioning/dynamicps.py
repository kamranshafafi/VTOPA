import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import json
import math
from typing import Dict, List, Tuple, Set
from itertools import combinations
import time

def determine_wifi_frequency_hz(inputs: dict) -> float:
    wifi_standard = inputs["configSim"]["wifiStandard"]
    channel_number = float(inputs["defaultValues"]["wifiChannelNumber"])
    
    if wifi_standard == "WIFI_STANDARD_80211ac":
        return (5e3 + 5 * channel_number) * (1e6)
    else:
        return (2407 + 5 * channel_number) * (1e6)

def calculate_radius(snr: float, pt: float, frequency: float, pn: float) -> float:
    power = (pt - snr - 20 * math.log10(frequency) - 20 * math.log10(4 * math.pi / 299792458.0) - pn) / 20
    return math.pow(10, power)

def get_spheres_data(json_file: str) -> Tuple[List[Tuple], List[float]]:
    with open(json_file, 'r') as file:
        inputs = json.load(file)
    
    frequency = determine_wifi_frequency_hz(inputs)
    pt = float(inputs["defaultValues"]["txpower"])
    pn = float(inputs["defaultValues"]["PN"])
    
    centers = []
    radii = []
    
    for ue in inputs["UENodes"]:
        centers.append(tuple(ue["position"]))
        radius = calculate_radius(float(ue["SNR"]), pt, frequency, pn)
        radii.append(radius)
    
    return centers, radii

def find_intersection_points(centers: List[Tuple], radii: List[float], 
                           sphere_indices: List[int], precision: float = 1.0) -> List[Tuple]:
    selected_centers = [centers[i-1] for i in sphere_indices]  # Adjust for 0-based indexing
    selected_radii = [radii[i-1] for i in sphere_indices]
    
    # Find the overlapping bounding box
    min_coords = [max(c - r for c, r in zip(coord, selected_radii)) for coord in zip(*selected_centers)]
    max_coords = [min(c + r for c, r in zip(coord, selected_radii)) for coord in zip(*selected_centers)]
    
    # Check if there's no possible overlap
    if any(max_coord < min_coord for min_coord, max_coord in zip(min_coords, max_coords)):
        return []
    
    # Calculate center of search space
    center = np.mean(selected_centers, axis=0)
    
    # Search in spherical coordinates around the center
    r_max = min(selected_radii)
    phi = np.linspace(0, 2*np.pi, int(20))
    theta = np.linspace(0, np.pi, int(10))
    r = np.linspace(0, r_max, int(r_max/precision))
    
    intersection_points = set()
    for r_val in r:
        for theta_val in theta:
            for phi_val in phi:
                x = round(center[0] + r_val * np.sin(theta_val) * np.cos(phi_val), 1)
                y = round(center[1] + r_val * np.sin(theta_val) * np.sin(phi_val), 1)
                z = round(center[2] + r_val * np.cos(theta_val), 1)
                
                # Check if point is within all selected spheres
                within_all = all(
                    math.sqrt((x - c[0])**2 + (y - c[1])**2 + (z - c[2])**2) <= r 
                    for c, r in zip(selected_centers, selected_radii)
                )
                if within_all:
                    intersection_points.add((x, y, z))
    
    return list(intersection_points)

def find_all_joint_areas(centers: List[Tuple], radii: List[float]) -> Dict:
    """Find ALL possible joint areas for ALL combinations of UEs"""
    joint_areas = {}
    area_id = 1
    n_ues = len(centers)
    
    # First try all UEs together
    print(f"\nTrying to find joint area for all {n_ues} UEs together...")
    all_ues = list(range(1, n_ues + 1))
    points = find_intersection_points(centers, radii, all_ues)
    
    if points:
        print(f"Found joint area with all {n_ues} UEs!")
        joint_areas[area_id] = {
            'spheres': all_ues,
            'points': points,
            'n_points': len(points)
        }
        area_id += 1
    
    # Now try all other combinations
    print("\nFinding all possible combinations...")
    for size in range(2, n_ues):  # Start from pairs up to n-1 UEs
        print(f"Checking combinations of {size} UEs...")
        for combination in combinations(range(1, n_ues + 1), size):
            points = find_intersection_points(centers, radii, list(combination))
            if points:  # If there's a valid intersection
                joint_areas[area_id] = {
                    'spheres': list(combination),
                    'points': points,
                    'n_points': len(points)
                }
                area_id += 1
    
    return joint_areas

def find_best_combination(joint_areas: Dict, total_ues: int) -> List[int]:
    """Find best combination of joint areas that covers all UEs, stopping early if good solution found"""
    
    # First try single areas (best case)
    print("Checking single areas...")
    for area_id in joint_areas.keys():
        covered_ues = set(joint_areas[area_id]['spheres'])
        if len(covered_ues) == total_ues:
            print("Found perfect solution with single area!")
            return [area_id]
    
    # Try combinations of 2 areas (second best case)
    print("Checking combinations of 2 areas...")
    for areas_combo in combinations(joint_areas.keys(), 2):
        covered_ues = set()
        for area_id in areas_combo:
            covered_ues.update(joint_areas[area_id]['spheres'])
        
        if len(covered_ues) == total_ues:
            print("Found good solution with two areas!")
            return list(areas_combo)
    
    print("No solution found with 1 or 2 areas. Searching for other combinations...")
    # If no good solution found, continue with larger combinations
    best_combination = None
    min_areas = float('inf')
    
    for n_areas in range(3, len(joint_areas) + 1):
        print(f"Checking combinations of {n_areas} areas...")
        for areas_combo in combinations(joint_areas.keys(), n_areas):
            covered_ues = set()
            for area_id in areas_combo:
                covered_ues.update(joint_areas[area_id]['spheres'])
            
            if len(covered_ues) == total_ues:
                min_areas = n_areas
                best_combination = areas_combo
                print(f"Found solution with {n_areas} areas.")
                return list(best_combination)  # Return first solution found
    
    return list(best_combination) if best_combination else []

def export_positions_to_json(joint_areas: Dict):
    """Export joint area positions to pso.json"""
    export_data = {}
    
    for area_id, area_data in joint_areas.items():
        # Convert points to list of dictionaries with rounded values
        formatted_points = [
            {
                "x": round(x, 1),
                "y": round(y, 1),
                "z": round(z, 1)
            }
            for x, y, z in area_data['points']
        ]
        
        export_data[f"joint_area_{area_id}"] = {
            "ues_involved": area_data['spheres'],
            "number_of_points": area_data['n_points'],
            "positions": formatted_points
        }
    
    with open('pso.json', 'w') as f:
        json.dump(export_data, f, indent=4)
    
    print(f"\nExported {len(joint_areas)} joint areas to pso.json")

def visualize_joint_areas(centers: List[Tuple], radii: List[float], joint_areas: Dict):
    fig = plt.figure(figsize=(12, 8))
    ax = fig.add_subplot(111, projection='3d')
    
    # Plot each sphere
    for i, (center, radius) in enumerate(zip(centers, radii)):
        u = np.linspace(0, 2 * np.pi, 50)
        v = np.linspace(0, np.pi, 50)
        x = radius * np.outer(np.cos(u), np.sin(v)) + center[0]
        y = radius * np.outer(np.sin(u), np.sin(v)) + center[1]
        z = radius * np.outer(np.ones(np.size(u)), np.cos(v)) + center[2]
        
        ax.plot_surface(x, y, z, color=f'C{i}', alpha=0.1)
        ax.scatter(center[0], center[1], center[2], color=f'C{i}', label=f'UE {i+1}')
        ax.text(center[0], center[1], center[2], f'UE{i+1}', color='black', fontsize=8)
    
    # Plot joint areas with different colors
    colors = plt.cm.rainbow(np.linspace(0, 1, len(joint_areas)))
    for idx, (area_id, area_data) in enumerate(joint_areas.items()):
        points = area_data['points']
        if points:
            x_shared, y_shared, z_shared = zip(*points)
            ax.scatter(x_shared, y_shared, z_shared, 
                      color=colors[idx], 
                      label=f'Area {area_id} (UEs {area_data["spheres"]}, {area_data["n_points"]} points)', 
                      alpha=0.5, s=10)
    
    ax.set_xlabel('X (meters)')
    ax.set_ylabel('Y (meters)')
    ax.set_zlabel('Z (meters)')
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    
    plt.title('UE Coverage Spheres and Joint Areas')
    plt.tight_layout()
    plt.show()

def main():
    start_time = time.time()
    
    print("Loading data from Input.json...")
    centers, radii = get_spheres_data('Input.json')
    
    print("\nFinding all possible joint areas...")
    joint_areas = find_all_joint_areas(centers, radii)
    
    print(f"\nFound {len(joint_areas)} possible joint areas in {time.time() - start_time:.2f} seconds")
    
    print("\nAll Possible Joint Areas Found:")
    for area_id, area_data in joint_areas.items():
        print(f"\nArea {area_id}:")
        print(f"  UEs involved: {area_data['spheres']} ({len(area_data['spheres'])} UEs)")
        print(f"  Number of points: {area_data['n_points']}")
    
    # Find best combination
    print("\nFinding best combination of areas to cover all UEs...")
    best_areas = find_best_combination(joint_areas, len(centers))
    
    if best_areas:
        print("\nBest combination found:")
        covered_ues = set()
        for area_id in best_areas:
            print(f"\nArea {area_id}:")
            print(f"  UEs involved: {joint_areas[area_id]['spheres']} ({len(joint_areas[area_id]['spheres'])} UEs)")
            print(f"  Number of points: {joint_areas[area_id]['n_points']}")
            covered_ues.update(joint_areas[area_id]['spheres'])
        print(f"\nTotal areas needed: {len(best_areas)}")
        print(f"All UEs covered: {sorted(list(covered_ues))}")
        
        # Create new joint_areas dict with only best areas
        selected_joint_areas = {k: joint_areas[k] for k in best_areas}
        
        # Export selected areas to pso.json
        export_positions_to_json(selected_joint_areas)
        
        print("\nCreating visualization...")
        visualize_joint_areas(centers, radii, selected_joint_areas)
    else:
        print("Could not find a combination to cover all UEs")

if __name__ == "__main__":
    main()