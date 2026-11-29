
import cv2
import numpy as np
import json
from pathlib import Path

class BuildingHeightCalculator:
    def __init__(self):
        self.images = []
        self.building_data = None
        self.heights_per_view = {}
        
    def load_images(self):
        """Load all four perspective images"""
        for i in range(1, 5):
            img = cv2.imread(f'Image{i}.jpg')
            if img is None:
                raise FileNotFoundError(f'Image{i}.jpg not found')
            self.images.append(img)
    
    def load_building_data(self):
        """Load existing building corner coordinates"""
        with open('building_car_coordinates.json', 'r') as f:
            self.building_data = json.load(f)
    
    def detect_vertical_edges(self, image):
        """Detect vertical edges in image"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        # Vertical edge detection
        sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        edges = cv2.normalize(sobelx, None, 0, 255, cv2.NORM_MINMAX)
        edges = np.uint8(edges)
        return edges
    
    def find_building_height(self, image, edges):
        """Find building height in one image using edge detection"""
        heights = []
        
        # Convert to grayscale for processing
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Parameters for vertical line detection
        min_line_length = image.shape[0] // 3  # Minimum height
        max_line_gap = 50  # Maximum gap between line segments
        
        # Detect lines using HoughLinesP
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, 
                               threshold=100,
                               minLineLength=min_line_length,
                               maxLineGap=max_line_gap)
        
        if lines is not None:
            valid_heights = []
            for line in lines:
                x1, y1, x2, y2 = line[0]
                # Only consider nearly vertical lines
                if abs(x2 - x1) < 30:  # Allow small horizontal deviation
                    height = abs(y2 - y1)
                    valid_heights.append(height)
            
            if valid_heights:
                # Take median of detected heights to avoid outliers
                heights.append(np.median(valid_heights))
        
        return heights
    
    def calculate_heights(self):
        """Calculate building heights from all views"""
        try:
            self.load_images()
            self.load_building_data()
            
            all_building_heights = {}
            
            # Process each image
            for idx, image in enumerate(self.images):
                edges = self.detect_vertical_edges(image)
                heights = self.find_building_height(image, edges)
                
                if heights:
                    self.heights_per_view[f'view_{idx+1}'] = heights
            
            # Combine measurements from all views
            for building_id in range(1, len(self.building_data['buildings']) + 1):
                heights_for_building = []
                
                for view, heights in self.heights_per_view.items():
                    if heights:  # If we got measurements from this view
                        heights_for_building.extend(heights)
                
                if heights_for_building:
                    # Calculate final height using median to avoid outliers
                    median_height = np.median(heights_for_building)
                    # Calculate standard deviation to assess consistency
                    std_dev = np.std(heights_for_building)
                    
                    all_building_heights[building_id] = {
                        'height_pixels': int(median_height),
                        'std_dev': float(std_dev),
                        'measurements': len(heights_for_building)
                    }
            
            # Save results
            with open('building_heights_multi_view.json', 'w') as f:
                json.dump({
                    'building_heights': all_building_heights,
                    'metadata': {
                        'number_of_views': len(self.images),
                        'measurement_unit': 'pixels'
                    }
                }, f, indent=4)
            
            # Print results
            print("\nCalculated Building Heights:")
            for building_id, data in all_building_heights.items():
                print(f"\nBuilding {building_id}:")
                print(f"  Height: {data['height_pixels']} pixels")
                print(f"  Standard Deviation: {data['std_dev']:.2f} pixels")
                print(f"  Number of measurements: {data['measurements']}")
            
            return all_building_heights
            
        except Exception as e:
            print(f"Error: {e}")
            return None

if __name__ == "__main__":
    calculator = BuildingHeightCalculator()
    heights = calculator.calculate_heights()
