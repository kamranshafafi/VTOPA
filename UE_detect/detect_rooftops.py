import json
import cv2
import numpy as np

def draw_cars_from_json(json_file):
    """
    Read car positions from JSON file and draw them on a white canvas.
    
    Args:
        json_file: Path to the JSON file containing car positions
    """
    # Read the JSON file
    with open(json_file, 'r') as f:
        data = json.load(f)
    
    # Get image dimensions from the JSON
    image_width = data['image_size']['width']
    image_height = data['image_size']['height']
    
    # Create a white canvas with the same dimensions as the original image
    canvas = np.ones((image_height, image_width, 3), dtype=np.uint8) * 255
    
    # Draw each car
    for car in data['detections']:
        # Get coordinates
        coords = car['coordinates']
        top_left = tuple(map(int, coords['top_left']))
        bottom_right = tuple(map(int, coords['bottom_right']))
        
        # Draw rectangle
        cv2.rectangle(canvas, top_left, bottom_right, (0, 0, 255), 2)  # Red color, 2px thickness
        
        # Add car ID label
        car_id = str(car['car_id'])
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(canvas, f"Car {car_id}", 
                    (top_left[0], top_left[1] - 10),  # Position above the rectangle
                    font, 0.5, (0, 0, 0), 1)  # Black color, 1px thickness
    
    # Save the visualization
    output_filename = 'cars_visualization.jpg'
    cv2.imwrite(output_filename, canvas)
    print(f"Visualization saved as {output_filename}")

# Run the visualization
if __name__ == "__main__":
    json_file = "car_positions.json"  # Make sure this matches your JSON file name
    draw_cars_from_json(json_file)