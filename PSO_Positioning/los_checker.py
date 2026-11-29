import json
import numpy as np
from typing import List, Tuple, Dict

def check_los_conditions(json_file: str, uav_position: List[float]) -> Dict[int, bool]:
    """
    Check Line of Sight conditions between a UAV and UEs considering buildings.
    """
    # Load JSON data
    with open(json_file, 'r') as f:
        data = json.load(f)
    
    # Extract UEs and buildings
    ues = data['UENodes']
    buildings = data['Buildings']

    def check_line_building_intersection(start: np.ndarray, end: np.ndarray, building: dict) -> bool:
        """
        Check if line between start and end points intersects with building, considering ALL geometry.
        """
        building_height = building['top_corners'][0][2]
        building_base = building['bottom_corners'][0][2]
        bottom_corners = np.array(building['bottom_corners'])
        footprint = bottom_corners[:, :2]  # 2D footprint of building
        
        # Vector from start to end
        direction = end - start
        distance = np.linalg.norm(direction)
        unit_direction = direction / distance
        
        # Project line onto XY plane
        start_2d = start[:2]
        end_2d = end[:2]
        
        # Check if line passes through building's footprint
        # Use parametric line equation and check intersections
        for i in range(len(footprint)-1):
            p1 = footprint[i]
            p2 = footprint[i+1]
            
            # Check if the line segments intersect in 2D
            denominator = ((p2[1] - p1[1])*(end_2d[0] - start_2d[0]) - 
                         (p2[0] - p1[0])*(end_2d[1] - start_2d[1]))
            
            if abs(denominator) < 1e-10:  # Lines are parallel
                continue
                
            ua = (((p2[0] - p1[0])*(start_2d[1] - p1[1]) - 
                   (p2[1] - p1[1])*(start_2d[0] - p1[0])) / denominator)
            
            if ua < 0 or ua > 1:  # Intersection point isn't within line segment
                continue
                
            ub = (((end_2d[0] - start_2d[0])*(start_2d[1] - p1[1]) - 
                   (end_2d[1] - start_2d[1])*(start_2d[0] - p1[0])) / denominator)
            
            if ub < 0 or ub > 1:  # Intersection point isn't within building edge
                continue
                
            # If we get here, the lines intersect. Check the height at intersection point.
            intersection_point = start + ua * direction
            
            # If intersection point's height is below building height, we have blockage
            if intersection_point[2] <= building_height:
                return True
        
        # Additional check: if line endpoints are on opposite sides of building and height
        # is below building height at any point, we have blockage
        if np.min([start[2], end[2]]) < building_height:
            inside_start = point_inside_polygon(start[:2], footprint)
            inside_end = point_inside_polygon(end[:2], footprint)
            if inside_start != inside_end:  # Points on opposite sides
                return True
        
        return False

    def point_inside_polygon(point: np.ndarray, polygon: np.ndarray) -> bool:
        """
        Check if 2D point is inside polygon using ray-casting algorithm.
        """
        x, y = point[0], point[1]
        inside = False
        j = len(polygon) - 1
        
        for i in range(len(polygon)):
            if ((polygon[i][1] > y) != (polygon[j][1] > y) and
                x < (polygon[j][0] - polygon[i][0]) * (y - polygon[i][1]) /
                    (polygon[j][1] - polygon[i][1]) + polygon[i][0]):
                inside = not inside
            j = i
            
        return inside
    
    # Convert UAV position to numpy array
    uav_pos = np.array(uav_position)
    
    # Initialize results dictionary
    los_conditions = {}
    
    # Check each UE
    for ue in ues:
        ue_pos = np.array(ue['position'])
        ue_id = ue['id']
        
        print(f"\nChecking UE {ue_id}:")
        print(f"UAV position: {uav_pos}")
        print(f"UE position: {ue_pos}")
        
        # Initially assume we have LoS
        has_los = True
        
        # Vector from UAV to UE
        direction = ue_pos - uav_pos
        distance = np.linalg.norm(direction)
        
        # Calculate angle with horizontal plane
        horizontal_dist = np.linalg.norm(direction[:2])
        elevation_angle = np.arctan2(direction[2], horizontal_dist) * 180 / np.pi
        
        print(f"Distance: {distance:.2f}m")
        print(f"Elevation angle: {elevation_angle:.2f}°")
        
        # Check each building
        for building in buildings:
            building_height = building['top_corners'][0][2]
            if uav_pos[2] < building_height:
                print(f"UAV height ({uav_pos[2]:.1f}m) is below building height ({building_height:.1f}m)")
            
            if check_line_building_intersection(uav_pos, ue_pos, building):
                print(f"Building {building['id']} blocks LoS")
                has_los = False
                break
        
        los_conditions[ue_id] = has_los
        print(f"Final LoS status: {'LoS' if has_los else 'NLoS'}")
    
    return los_conditions

if __name__ == "__main__":
    # Test case
    uav_pos = [50, 50, 40]  # Example UAV position
    results = check_los_conditions("Input.json", uav_pos)
    print("\nFinal results:", results)