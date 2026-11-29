import numpy as np
import matplotlib.pyplot as plt
from typing import List, Dict, Tuple
import random
import json
import math
from los_checker import check_los_conditions
import time

def calculate_average_distance(position: List[float], ue_positions: List[List[float]]) -> float:
    """Calculate average distance from a position to all UEs"""
    distances = []
    for ue_pos in ue_positions:
        dx = position[0] - ue_pos[0]
        dy = position[1] - ue_pos[1]
        dz = position[2] - ue_pos[2]
        dist = math.sqrt(dx*dx + dy*dy + dz*dz)
        distances.append(dist)
    return sum(distances) / len(distances)

def calculate_global_bounds(input_data: dict) -> Dict:
    """Calculate global boundaries based on all UEs"""
    x_coords = []
    y_coords = []
    
    # Get coordinates from ALL UEs
    for ue in input_data['UENodes']:
        x_coords.append(ue['position'][0])
        y_coords.append(ue['position'][1])
    
    # Add ±10m buffer to boundaries
    buffer = 10.0
    return {
        'x_min': min(x_coords) - buffer,
        'x_max': max(x_coords) + buffer,
        'y_min': min(y_coords) - buffer,
        'y_max': max(y_coords) + buffer
    }

class Particle:
    def __init__(self, position_index: int, original_positions: List[Dict]):
        """Initialize particle with a position from pso.json"""
        self.original_positions = original_positions
        self.current_index = position_index
        self.best_index = position_index
        self.best_score = -np.inf
    
    def move_to_position(self, new_index: int):
        """Move to another position from original positions"""
        self.current_index = new_index
        
    def get_current_position(self) -> Dict:
        """Get current position from original positions"""
        return self.original_positions[self.current_index]
    
    def get_best_position(self) -> Dict:
        """Get best position from original positions"""
        return self.original_positions[self.best_index]

class PSO:
    def __init__(self, area_positions: List[Dict], target_ues: List[int], 
                 area_ue_positions: List[List[float]], area_bounds: Dict,
                 n_particles: int = 30, n_iterations: int = 100):
        self.target_ues = target_ues
        self.ue_positions = area_ue_positions
        self.n_iterations = n_iterations
        self.original_positions = area_positions
        
        # Get area boundaries
        x_min, x_max = area_bounds['x_min'], area_bounds['x_max']
        y_min, y_max = area_bounds['y_min'], area_bounds['y_max']
        
        # Print boundaries for UAV position
        print("\nUAV Position Boundaries for current area:")
        print(f"X: [{x_min:.1f}, {x_max:.1f}] meters")
        print(f"Y: [{y_min:.1f}, {y_max:.1f}] meters")
        print(f"Z: [15.0, 100.0] meters")
        
        # Filter valid positions for this area
        self.valid_indices = []
        for i, pos in enumerate(self.original_positions):
            if (pos['z'] >= 15.0 and
                x_min <= pos['x'] <= x_max and
                y_min <= pos['y'] <= y_max and
                pos['z'] <= 100.0):
                self.valid_indices.append(i)
        
        print(f"\nFound {len(self.valid_indices)} valid positions within bounds")
        
        if not self.valid_indices:
            raise ValueError("No valid positions found within bounds!")
        
        # Initialize particles
        self.particles = []
        for _ in range(n_particles):
            idx = random.choice(self.valid_indices)
            self.particles.append(Particle(idx, self.original_positions))
        
        # Track all positions with full LoS coverage
        self.good_positions = []
    
    def evaluate_fitness(self, position: Dict) -> Tuple[float, int]:
        """Calculate fitness score using los_checker"""
        position_list = [position['x'], position['y'], position['z']]
        los_results = check_los_conditions("Input.json", position_list)
        los_count = sum(1 for ue_id in self.target_ues if los_results.get(ue_id, False))
        return los_count / len(self.target_ues), los_count
    
    def optimize(self) -> List[Dict]:
        for iteration in range(self.n_iterations):
            print(f"Iteration {iteration + 1}/{self.n_iterations}")
            
            for particle in self.particles:
                # Evaluate current position
                current_pos = particle.get_current_position()
                score, los_count = self.evaluate_fitness(current_pos)
                
                # Only store positions that have LoS with all UEs
                if los_count == len(self.target_ues):  # Full LoS coverage
                    avg_distance = calculate_average_distance(
                        [current_pos['x'], current_pos['y'], current_pos['z']],
                        self.ue_positions
                    )
                    
                    self.good_positions.append({
                        'position_index': particle.current_index,
                        'position': current_pos,
                        'los_count': los_count,
                        'avg_distance': round(avg_distance, 2)
                    })
                
                # Update personal best
                if score > particle.best_score:
                    particle.best_score = score
                    particle.best_index = particle.current_index
            
            # Move particles to new positions
            for particle in self.particles:
                # Randomly select a new valid position
                new_index = random.choice(self.valid_indices)
                particle.move_to_position(new_index)
            
            print(f"Found {len(self.good_positions)} positions with full LoS coverage")
        
        # Sort good positions by average distance
        self.good_positions.sort(key=lambda x: x['avg_distance'])
        
        # Remove duplicates while preserving order
        unique_positions = []
        seen_indices = set()
        
        for pos in self.good_positions:
            if pos['position_index'] not in seen_indices:
                seen_indices.add(pos['position_index'])
                unique_positions.append(pos)
        
        return unique_positions

def visualize_2d_results(input_data: dict, all_areas_data: List[Dict]):
    """Create 2D visualization of buildings, UEs, and UAV positions for all areas"""
    plt.figure(figsize=(12, 8))
    
    # Plot buildings first
    for building in input_data['Buildings']:
        corners = np.array(building['bottom_corners'])
        footprint = np.vstack((corners[:, :2], corners[0, :2]))
        plt.fill(footprint[:, 0], footprint[:, 1], alpha=0.3, color='gray', 
                label='Buildings' if building == input_data['Buildings'][0] else "")
        plt.plot(footprint[:, 0], footprint[:, 1], 'k-', linewidth=1)
        center = np.mean(corners[:, :2], axis=0)
        plt.annotate(f'H={building["top_corners"][0][2]:.1f}m', 
                    xy=(center[0], center[1]), 
                    ha='center', va='center')
    
    # Use different colors for each area
    colors = ['r', 'b', 'g', 'm', 'c', 'y']
    all_ues = {ue['id']: ue for ue in input_data['UENodes']}
    
    # Plot each area
    for area_idx, area_data in enumerate(all_areas_data):
        color = colors[area_idx % len(colors)]
        area_name = area_data['name']
        target_ues = area_data['ues']
        good_positions = area_data['positions']
        
        # Calculate UE bounds for this area
        ue_x = []
        ue_y = []
        for ue_id in target_ues:
            ue = all_ues[ue_id]
            ue_x.append(ue['position'][0])
            ue_y.append(ue['position'][1])
        
        # Plot UE group boundary with small buffer
        buffer = 5.0  # smaller buffer for visual purposes
        plt.plot([min(ue_x)-buffer, max(ue_x)+buffer, 
                 max(ue_x)+buffer, min(ue_x)-buffer, 
                 min(ue_x)-buffer],
                [min(ue_y)-buffer, min(ue_y)-buffer, 
                 max(ue_y)+buffer, max(ue_y)+buffer, 
                 min(ue_y)-buffer], 
                f'{color}--', label=f'UE Group {area_name}')
        
        # Plot UE positions for this area
        for ue_id in target_ues:
            ue = all_ues[ue_id]
            plt.plot(ue['position'][0], ue['position'][1], f'{color}s', 
                    markersize=8, label=f'UEs Area {area_name}' if ue_id == target_ues[0] else "")
            plt.annotate(f'UE{ue_id}', 
                        xy=(ue['position'][0], ue['position'][1]),
                        xytext=(5, 5), textcoords='offset points')
        
        # Plot UAV positions for this area
        for i, pos in enumerate(good_positions[:5]):
            position = pos['position']
            plt.plot(position['x'], position['y'], f'{color}o', markersize=8,
                    label=f'UAV positions Area {area_name}' if i == 0 else "")
            plt.annotate(f'UAV{area_name}-{i+1}\n(h={position["z"]:.1f}m)', 
                        xy=(position['x'], position['y']),
                        xytext=(5, 5), textcoords='offset points')
    
    plt.xlabel('X (meters)')
    plt.ylabel('Y (meters)')
    plt.title('2D View of Buildings, UEs, and Best UAV Positions - All Areas')
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.grid(True)
    plt.axis('equal')
    plt.tight_layout()
    plt.show()

def main():
    print("Loading data from Input.json and pso.json...")
    
    # Load Input.json for UE positions and building data
    with open('Input.json', 'r') as f:
        input_data = json.load(f)
    
    # Load PSO positions
    with open('pso.json', 'r') as f:
        pso_data = json.load(f)
    
    # Calculate global boundaries once
    global_bounds = calculate_global_bounds(input_data)
    print("\nGlobal UAV boundaries:")
    print(f"X: [{global_bounds['x_min']:.1f}, {global_bounds['x_max']:.1f}] meters")
    print(f"Y: [{global_bounds['y_min']:.1f}, {global_bounds['y_max']:.1f}] meters")
    print(f"Z: [15.0, 100.0] meters")
    
    # Process each joint area
    results = {}
    all_areas_data = []  # Store data for visualization
    
    for area_name, area_data in pso_data.items():
        print(f"\nProcessing {area_name}...")
        
        # Get target UEs for this area
        target_ues = area_data['ues_involved']
        
        # Get UE positions for this area only
        area_ue_positions = [ue["position"] for ue in input_data["UENodes"] 
                           if ue["id"] in target_ues]
        
        try:
            # Run PSO for this area using global boundaries
            pso = PSO(area_data['positions'], target_ues, area_ue_positions, 
                     global_bounds)
            good_positions = pso.optimize()
            
            # Store results
            results[area_name] = {
                'target_ues': target_ues,
                'positions_found': len(good_positions),
                'good_positions': good_positions
            }
            
            # Store data for visualization
            if good_positions:  # Only add areas with successful positions
                all_areas_data.append({
                    'name': area_name,
                    'ues': target_ues,
                    'positions': good_positions
                })
            
            # Print results
            print(f"\nResults for {area_name}:")
            print(f"Found {len(good_positions)} positions with full LoS coverage")
            if good_positions:
                print("\nTop 5 positions (sorted by average distance to UEs):")
                for i, pos in enumerate(good_positions[:5]):
                    print(f"{i+1}. Position: [x={pos['position']['x']}, y={pos['position']['y']}, z={pos['position']['z']}]")
                    print(f"   Position index in pso.json: {pos['position_index']}")
                    print(f"   Average distance to UEs: {pos['avg_distance']:.2f} meters")
        
        except ValueError as e:
            print(f"Error processing area {area_name}: {str(e)}")
            results[area_name] = {
                'target_ues': target_ues,
                'positions_found': 0,
                'good_positions': [],
                'error': str(e)
            }
    
    # Create single visualization for all areas if any were successful
    if all_areas_data:
        visualize_2d_results(input_data, all_areas_data)
    
    # Save results to file
    with open('pso_results.json', 'w') as f:
        json.dump(results, f, indent=4)
    
    # Analyze area coverage
    area_success = {}
    for area_name, result in results.items():
        area_success[area_name] = result['positions_found'] > 0
    
    total_areas = len(results)
    successful_areas = sum(1 for success in area_success.values() if success)
    
    print("\nResults saved to pso_results.json")
    
    # Print final detailed summary for all areas
    print("\n" + "="*50)
    print("DETAILED RESULTS FOR ALL AREAS")
    print("="*50)
    
    for area_name, result in sorted(results.items()):
        print(f"\nResults for {area_name}:")
        print(f"Number of target UEs: {len(result['target_ues'])}")
        print(f"Target UEs: {result['target_ues']}")
        print(f"Total positions found: {result['positions_found']}")
        
        if result['positions_found'] > 0:
            print("\nTop 5 positions (sorted by average distance to UEs):")
            for i, pos in enumerate(result['good_positions'][:5]):
                print(f"{i+1}. Position: [x={pos['position']['x']:.1f}, y={pos['position']['y']:.1f}, z={pos['position']['z']:.1f}]")
                print(f"   Position index in pso.json: {pos['position_index']}")
                print(f"   Average distance to UEs: {pos['avg_distance']:.2f} meters")
        else:
            if 'error' in result:
                print(f"Error: {result['error']}")
            else:
                print("No valid positions found with full LoS coverage")
        print("-"*50)
    
    # Print overall summary
    print("\n" + "="*50)
    print("AREA COVERAGE SUMMARY")
    print("="*50)
    print(f"\nTotal number of areas processed: {total_areas}")
    print(f"Areas with successful positions: {successful_areas}/{total_areas}")
    print(f"Coverage rate: {(successful_areas/total_areas)*100:.1f}%")

if __name__ == "__main__":
    main()