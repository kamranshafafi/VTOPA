
import cv2
import numpy as np
import json

def create_labeled_visualization():
    try:
        # Load Image 2 (top view)
        image = cv2.imread('Image3.jpg')
        if image is None:
            raise FileNotFoundError("Image3.jpg not found")
            
        # Load heights from our calculated data
        with open('building_heights_multi_view.json', 'r') as f:
            height_data = json.load(f)
            
        # Load building coordinates
        with open('building_car_coordinates.json', 'r') as f:
            building_data = json.load(f)
            
        # Font settings
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 1
        thickness = 2
        
        # Process each building
        for building in building_data['buildings']:
            building_id = building['building_id']
            corners = building['corners']
            
            # Calculate centroid of the building
            x_coords = [corner['x'] for corner in corners]
            y_coords = [corner['y'] for corner in corners]
            centroid_x = int(np.mean(x_coords))
            centroid_y = int(np.mean(y_coords))
            
            # Get height for this building
            height = height_data['building_heights'][str(building_id)]['height_pixels']
            
            # Create label text
            label = f"Building {building_id}"
            height_text = f"H: {height}px"
            
            # Draw white background for text (for better visibility)
            (label_width, label_height), _ = cv2.getTextSize(label, font, font_scale, thickness)
            (height_width, height_height), _ = cv2.getTextSize(height_text, font, font_scale, thickness)
            
            # Background for building number
            cv2.rectangle(image,
                        (centroid_x - 5, centroid_y - label_height - 5),
                        (centroid_x + label_width + 5, centroid_y + 5),
                        (255, 255, 255),
                        -1)
            
            # Background for height
            cv2.rectangle(image,
                        (centroid_x - 5, centroid_y + 10),
                        (centroid_x + height_width + 5, centroid_y + height_height + 20),
                        (255, 255, 255),
                        -1)
            
            # Draw labels
            cv2.putText(image, 
                       label,
                       (centroid_x, centroid_y),
                       font,
                       font_scale,
                       (0, 0, 255),  # Red color
                       thickness)
            
            cv2.putText(image, 
                       height_text,
                       (centroid_x, centroid_y + height_height + 15),
                       font,
                       font_scale,
                       (0, 255, 0),  # Green color
                       thickness)
        
        # Save the labeled image
        output_filename = 'buildings_labeled_with_heights.jpg'
        cv2.imwrite(output_filename, image)
        print(f"Saved labeled visualization as {output_filename}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    create_labeled_visualization()
