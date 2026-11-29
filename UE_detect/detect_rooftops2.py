import cv2
import numpy as np
import json

class BuildingCarMapper:
    def __init__(self):
        # Load the original image to get dimensions
        self.original = cv2.imread("Image3.jpg")
        if self.original is None:
            raise FileNotFoundError("Could not find Image3.jpg")
        
        # Store image dimensions
        self.height, self.width = self.original.shape[:2]
        
        # Create a white canvas
        self.canvas = np.ones((self.height, self.width, 3), dtype=np.uint8) * 255
        
        # Load car coordinates from JSON
        try:
            with open("car_positions.json", 'r') as f:
                self.car_data = json.load(f)
                
            # Draw existing cars on the canvas
            self.draw_cars()
        except FileNotFoundError:
            raise FileNotFoundError("Could not find car_positions.json")
            
        # Store corner points for rooftops
        self.rooftop_corners = []
        self.current_rooftop = []
        
        # Create windows
        cv2.namedWindow('Original Image')
        cv2.namedWindow('Visualization')
        
        # Set mouse callback
        cv2.setMouseCallback('Original Image', self.mark_corner)
        
    def draw_cars(self):
        """Draw all cars from the JSON data onto the canvas"""
        for car in self.car_data["detections"]:
            coords = car['coordinates']
            top_left = tuple(map(int, coords['top_left']))
            bottom_right = tuple(map(int, coords['bottom_right']))
            
            # Draw rectangle for car
            cv2.rectangle(self.canvas, top_left, bottom_right, (0, 0, 255), 2)  # Red color
            
            # Add car ID label
            car_id = str(car['car_id'])
            cv2.putText(self.canvas, f"Car {car_id}", 
                        (top_left[0], top_left[1] - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    def mark_corner(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
        # If we have points and click is near the first point, complete the polygon
            if len(self.current_rooftop) >= 3:
                first_point = self.current_rooftop[0]
                # Check if click is near the first point (within 10 pixels)
                if abs(x - first_point[0]) < 10 and abs(y - first_point[1]) < 10:
                    # Use the first point's coordinates for perfect closure
                    self.current_rooftop.append(first_point)
                    self.rooftop_corners.append(self.current_rooftop)
                    
                    # Draw the complete rooftop on both images
                    pts = np.array(self.current_rooftop, np.int32)
                    pts = pts.reshape((-1, 1, 2))
                    
                    # Draw on original (for reference)
                    cv2.polylines(self.original, [pts], True, (0, 255, 0), 2)
                    
                    # Draw on canvas with fill
                    cv2.fillPoly(self.canvas, [pts], (144, 238, 144))  # Light green fill
                    cv2.polylines(self.canvas, [pts], True, (0, 100, 0), 2)  # Dark green border
                    
                    # Add building label
                    building_id = len(self.rooftop_corners)
                    centroid = np.mean(pts, axis=0).astype(int)[0]
                    cv2.putText(self.canvas, f"Building {building_id}", 
                                (centroid[0]-30, centroid[1]),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
                    
                    # Reset for next rooftop
                    self.current_rooftop = []
                    
                else:
                    # Add new point normally
                    self.current_rooftop.append((x, y))
                    cv2.circle(self.original, (x, y), 3, (0, 255, 0), -1)
                    cv2.circle(self.canvas, (x, y), 3, (0, 255, 0), -1)
                    
                    # Draw line from previous point
                    prev_point = self.current_rooftop[-2]
                    curr_point = self.current_rooftop[-1]
                    cv2.line(self.original, prev_point, curr_point, (0, 255, 0), 2)
                    cv2.line(self.canvas, prev_point, curr_point, (0, 255, 0), 2)

            else:
                # Add first points normally
                self.current_rooftop.append((x, y))
                cv2.circle(self.original, (x, y), 3, (0, 255, 0), -1)
                cv2.circle(self.canvas, (x, y), 3, (0, 255, 0), -1)
                
                # Draw line if we have more than one point
                if len(self.current_rooftop) > 1:
                    prev_point = self.current_rooftop[-2]
                    curr_point = self.current_rooftop[-1]
                    cv2.line(self.original, prev_point, curr_point, (0, 255, 0), 2)
                    cv2.line(self.canvas, prev_point, curr_point, (0, 255, 0), 2)

            # Update displays
            cv2.imshow('Original Image', self.original)
            cv2.imshow('Visualization', self.canvas)        
        
    
    def run(self):
        print("\nBuilding and Car Mapping Tool")
        print("-----------------------------")
        print("Instructions:")
        print("1. Click to mark 4 corners of each building in the Original Image")
        print("2. Press 's' to save the coordinates and visualization")
        print("3. Press 'r' to reset the last building")
        print("4. Press 'q' to quit")
        print("-----------------------------\n")
        
        while True:
            cv2.imshow('Original Image', self.original)
            # cv2.imshow('Visualization', self.canvas)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('s'):
                self.save_coordinates()
                cv2.imwrite('building_car_visualization.jpg', self.canvas)
                print("Saved visualization as building_car_visualization.jpg")
            elif key == ord('q'):
                break
            elif key == ord('r'):
                self.reset_last_building()
    
    def reset_last_building(self):
        if self.current_rooftop:
            self.current_rooftop = []
            # Reset canvas and redraw everything
            self.canvas = np.ones((self.height, self.width, 3), dtype=np.uint8) * 255
            self.draw_cars()
            # Redraw all complete buildings
            for idx, rooftop in enumerate(self.rooftop_corners, 1):
                pts = np.array(rooftop, np.int32)
                pts = pts.reshape((-1, 1, 2))
                cv2.fillPoly(self.canvas, [pts], (144, 238, 144))  # Light green fill
                cv2.polylines(self.canvas, [pts], True, (0, 100, 0), 2)  # Dark green border
                # Add building label
                centroid = np.mean(pts, axis=0).astype(int)[0]
                cv2.putText(self.canvas, f"Building {idx}", 
                          (centroid[0]-30, centroid[1]),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
            # Reload original image
            self.original = cv2.imread("Image3.jpg")
            cv2.imshow('Original Image', self.original)
            cv2.imshow('Visualization', self.canvas)
            print("Reset current building points")
    
    def save_coordinates(self):
        output_data = {
            "image_size": {
                "width": self.width,
                "height": self.height
            },
            "cars": self.car_data["detections"],
            "buildings": []
        }
        
        for idx, rooftop in enumerate(self.rooftop_corners, 1):
            output_data["buildings"].append({
                "building_id": idx,
                "corners": [
                    {"x": int(x), "y": int(y)} 
                    for x, y in rooftop
                ]
            })
        
        # Save to JSON file
        with open('building_car_coordinates.json', 'w') as f:
            json.dump(output_data, f, indent=4)
        
        print(f"Saved {len(self.rooftop_corners)} buildings to building_car_coordinates.json")

# Run the mapper
if __name__ == "__main__":
    try:
        mapper = BuildingCarMapper()
        mapper.run()
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Please make sure all required files are in the current directory:")
        print("- Image3.jpg")
        print("- car_positions.json")
    finally:
        cv2.destroyAllWindows()