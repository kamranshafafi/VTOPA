
import json
import numpy as np

def calculate_car_dimensions(car_coords):
    """Calculate car length in pixels"""
    x_tl = car_coords['top_left'][0]
    y_tl = car_coords['top_left'][1]
    x_br = car_coords['bottom_right'][0]
    y_br = car_coords['bottom_right'][1]
    
    # Calculate diagonal length as car length
    length_pixels = np.sqrt((x_br - x_tl)**2 + (y_br - y_tl)**2)
    return length_pixels

def calculate_conversion_ratio(car_data, reference_length_meters=4.5):
    """Calculate pixels to meters conversion ratio using car lengths"""
    car_lengths = []
    for car in car_data['cars']:
        length = calculate_car_dimensions(car['coordinates'])
        car_lengths.append(length)
    
    # Use median length to avoid outliers
    median_length_pixels = np.median(car_lengths)
    
    # Calculate conversion ratio (meters per pixel)
    return reference_length_meters / median_length_pixels

def convert_to_meters(x, y, ratio):
    """Convert pixel coordinates to meters and round to 1 decimal"""
    x_m = round(x * ratio, 1)
    y_m = round(y * ratio, 1)
    return x_m, y_m

def calculate_car_center(car_coords, conversion_ratio):
    """Calculate center point from car coordinates in meters"""
    x_tl = car_coords['top_left'][0]
    y_tl = car_coords['top_left'][1]
    x_br = car_coords['bottom_right'][0]
    y_br = car_coords['bottom_right'][1]
    
    center_x = (x_tl + x_br) / 2
    center_y = (y_tl + y_br) / 2
    
    # Convert to meters and round
    center_x_m, center_y_m = convert_to_meters(center_x, center_y, conversion_ratio)
    
    return [float(center_x_m), float(center_y_m), 1.0]

def create_input_file():
    try:
        # Load the building_car_coordinates.json file
        with open('building_car_coordinates.json', 'r') as f:
            data = json.load(f)
            
        # Load building heights
        with open('building_heights_multi_view.json', 'r') as f:
            height_data = json.load(f)
        
        # Calculate conversion ratio
        conversion_ratio = calculate_conversion_ratio(data)
        print(f"\nConversion ratio: {conversion_ratio:.6f} meters/pixel")
        
        # Count cars and buildings
        num_cars = len(data['cars'])
        num_buildings = len(data['buildings'])
        
        print(f"Number of Cars: {num_cars}")
        print(f"Number of Buildings: {num_buildings}")
        
        # Create configSim section
        config_sim = {
            "mobilityModel": "const",
            "enableGym": True,
            "path": "/scratch/fw-phd/",    
            "RemotStManager": "id",
            "wifiStandard": "WIFI_STANDARD_80211ac",
            "trafficProtocol": "udp",
            "fixedMCS": 2
        }
        
        # Create defaultValues section
        default_values = {
            "openGymPort": 5555,
            "simSeed": 1,
            "channelBW": 160,
            "GuardInterval": 800,
            "wifiChannelNumber": 50,
            "PN": -85,
            "antennaGain": 0.0,
            "txpower": 20.0,
            "simRun": 1,
            "simDuration": 100
        }
        
        # Create UENodes list with rounded meter coordinates
        ue_nodes = []
        for car in data['cars']:
            position = calculate_car_center(car['coordinates'], conversion_ratio)
            ue_node = {
                "id": car['car_id'],
                "position": position,
                "SNR": 11.0,
                "DataRate": "58.5Mbps"
            }
            ue_nodes.append(ue_node)
        
        # Create Buildings list with rounded meter coordinates
        buildings = []
        for building in data['buildings']:
            corners = building['corners']
            height = height_data['building_heights'][str(building['building_id'])]['height_pixels']
            
            # Convert height to meters and round
            height_meters = round(height * conversion_ratio, 1)
            
            # Convert corner coordinates to meters and round
            bottom_corners = []
            top_corners = []
            
            for corner in corners:
                x_m, y_m = convert_to_meters(corner['x'], corner['y'], conversion_ratio)
                bottom_corners.append([x_m, y_m, 0.0])
                top_corners.append([x_m, y_m, height_meters])
            
            buildings.append({
                "id": building['building_id'],
                "bottom_corners": bottom_corners,
                "top_corners": top_corners
            })
        
        # Create complete output structure
        output_data = {
            "configSim": config_sim,
            "defaultValues": default_values,
            "UENodes": ue_nodes,
            "Buildings": buildings
        }
        
        # Save to Input.json
        with open('Input.json', 'w') as f:
            json.dump(output_data, f, indent=4)
        
        print(f"\nCreated Input.json with rounded coordinates in meters")
        print(f"- {num_cars} UE nodes")
        print(f"- {num_buildings} buildings")
        return output_data

    except FileNotFoundError as e:
        print(f"Error: {e}")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    input_data = create_input_file()

# Changes made:
# 1. Modified convert_to_meters() to round coordinates to 1 decimal place
# 2. Added rounding for height conversion
# 3. All coordinate values (x, y, z) in the output will now have only one decimal place

# Would you like me to make any adjustments to this rounding approach?