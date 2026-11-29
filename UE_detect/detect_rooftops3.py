import cv2
import numpy as np
import json

def draw_arrow(image, start, end, color, thickness=2, arrow_size=20):
    """Draw an arrow on the image"""
    cv2.arrowedLine(image, start, end, color, thickness, tipLength=0.3)

def calculate_car_center(coords):
    """Calculate center point from car coordinates"""
    x_tl = coords['top_left'][0]
    y_tl = coords['top_left'][1]
    x_br = coords['bottom_right'][0]
    y_br = coords['bottom_right'][1]
    
    center_x = int((x_tl + x_br) / 2)
    center_y = int((y_tl + y_br) / 2)
    
    return (center_x, center_y)

def visualize_corners_and_centers():
    # Load the visualization image
    image = cv2.imread('building_car_visualization.jpg')
    if image is None:
        raise FileNotFoundError("Could not find building_car_visualization.jpg")
    
    # Define navy blue color (BGR format)
    navy_blue = (128, 0, 0)  # Dark blue color
    
    try:
        with open('building_car_coordinates.json', 'r') as f:
            data = json.load(f)
            
        # Draw building corners
        for building in data['buildings']:
            corners = building['corners']
            for corner in corners:
                x = corner['x']
                y = corner['y']
                cv2.circle(image, (x, y), 3, (0, 0, 255), -1)
                coord_text = f"({x},{y})"
                cv2.putText(image, coord_text, 
                           (x+5, y+5),
                           cv2.FONT_HERSHEY_SIMPLEX, 
                           0.4,
                           (0, 0, 255),
                           1)
        
        # Draw car centers with navy blue
        for car in data['cars']:
            # Calculate center
            center = calculate_car_center(car['coordinates'])
            
            # Draw center point
            cv2.circle(image, center, 3, navy_blue, -1)  # Navy blue dot
            
            # Add coordinates text
            coord_text = f"({center[0]},{center[1]})"
            cv2.putText(image, coord_text, 
                       (center[0]+5, center[1]+5),
                       cv2.FONT_HERSHEY_SIMPLEX, 
                       0.4,
                       navy_blue,  # Navy blue text
                       1)
        
        # Mark the origin (0,0) point
        cv2.circle(image, (0, 0), 5, (255, 0, 0), -1)
        cv2.circle(image, (0, 0), 8, (255, 0, 0), 2)
        
        # Label the origin
        cv2.putText(image, "(0,0)", 
                   (5, 15),
                   cv2.FONT_HERSHEY_SIMPLEX, 
                   0.5,
                   (255, 0, 0),
                   2)
        
        # Draw coordinate system arrows
        arrow_length = 100
        # X-axis arrow
        draw_arrow(image, (0, 0), (arrow_length, 0), (255, 0, 0), 2)
        cv2.putText(image, "+X", 
                   (arrow_length + 5, 15),
                   cv2.FONT_HERSHEY_SIMPLEX, 
                   0.7,
                   (255, 0, 0),
                   2)
        
        # Y-axis arrow
        draw_arrow(image, (0, 0), (0, arrow_length), (255, 0, 0), 2)
        cv2.putText(image, "+Y", 
                   (5, arrow_length + 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 
                   0.7,
                   (255, 0, 0),
                   2)
        
        # Save the result
        output_filename = 'buildings_and_car_centers.jpg'
        cv2.imwrite(output_filename, image)
        print(f"Saved visualization with building corners and car centers as {output_filename}")
        
    except FileNotFoundError:
        raise FileNotFoundError("Could not find building_car_coordinates.json")

if __name__ == "__main__":
    try:
        visualize_corners_and_centers()
    except Exception as e:
        print(f"Error: {e}")
        print("Please make sure both files exist in the current directory:")
        print("- building_car_visualization.jpg")
        print("- building_car_coordinates.json")