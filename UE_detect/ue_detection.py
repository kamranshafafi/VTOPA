from inference_sdk import InferenceHTTPClient, InferenceConfiguration
import supervision as sv
import cv2
import json
import os

# Image file
image_file = "Image3.jpg"
image = cv2.imread(image_file)

# Model ID and configuration
ue_model = "satalite/6"
custom_config = InferenceConfiguration(confidence_threshold=0.05)

# Roboflow credentials: set the environment variable ROBOFLOW_API_KEY before running
CLIENT = InferenceHTTPClient(
    api_url="https://detect.roboflow.com",
    api_key=os.environ["ROBOFLOW_API_KEY"]
)

def run_model(image, model_id):
    """
    Runs the specified model on the given image.

    Args:
        image: The input image to be processed.
        model_id: The ID of the model to be used for inference.

    Returns:
        The result of the inference.
    """
    with CLIENT.use_configuration(custom_config):
        result = CLIENT.infer(image, model_id=model_id)
    return result

def get_bounding_boxes(detections):
    """
    Extract bounding box coordinates from detections.

    Args:
        detections: List of detections returned by the model.

    Returns:
        List of tuples: (xA, yA, xD, yD), the coordinates of bounding boxes.
    """
    coordinates = []
    for detection in detections:
        xA, yA, xD, yD = detection[0]
        coordinates.append((xA, yA, xD, yD))
    return coordinates

def calculate_corners(coordinates):
    """
    Calculate the corner coordinates (top-right, bottom-left) from bounding boxes.

    Args:
        coordinates: List of bounding box coordinates.

    Returns:
        List of corner coordinates.
    """
    result = []
    for rect in coordinates:
        x_top_left, y_top_left, x_bottom_right, y_bottom_right = rect
        
        # Calculate top-right and bottom-left coordinates
        x_top_right = x_bottom_right
        y_top_right = y_top_left
        x_bottom_left = x_top_left
        y_bottom_left = y_bottom_right
        
        # Append the results to the list
        result.append((x_top_left, y_top_left, x_bottom_right, y_bottom_right, x_top_right, y_top_right, x_bottom_left, y_bottom_left))
    
    return result

def print_ue_corners(ue_corners):
    """
    Print the coordinates of detected objects with numbering.
    """
    length = len(ue_corners)
    print(f"Number of objects detected: {length}")
    for idx, ue in enumerate(ue_corners, 1):  # Starting from 1 for numbering
        x_top_left, y_top_left, x_bottom_right, y_bottom_right, x_top_right, y_top_right, x_bottom_left, y_bottom_left = ue
        print(f"Car {idx}:")
        print(f"Top-left corner: ({x_top_left},{y_top_left})")
        print(f"Bottom-right corner: ({x_bottom_right},{y_bottom_right})")
        print(f"Top-right corner: ({x_top_right},{y_top_right})")
        print(f"Bottom-left corner: ({x_bottom_left},{y_bottom_left})")

# Run model and get detections
detected_ues = run_model(image, ue_model)

# Load detections into the Supervision Detections API
ue_detections = sv.Detections.from_inference(detected_ues)

# Get bounding boxes for detected UEs (cars)
ue_bbox = get_bounding_boxes(ue_detections)

# Calculate the corners for each bounding box
ue_corners = calculate_corners(ue_bbox)

# Print out the coordinates of the corners with numbering
print_ue_corners(ue_corners)

# Get the size of the image (width and height)
image_height, image_width = image.shape[:2]
print(f"Image size: {image_width}x{image_height}")

# Annotate the image with bounding boxes and confidence scores
bounding_box_annotator = sv.BoundingBoxAnnotator()
label_annotator = sv.LabelAnnotator()

# Annotate the image with the bounding boxes and labels
annotated_image = bounding_box_annotator.annotate(scene=image, detections=ue_detections)

# Add numbered labels to the bounding boxes
annotated_image = label_annotator.annotate(scene=annotated_image, detections=ue_detections, labels=[
    f"Car {i+1} {confidence:.2f}"  # Adding a unique number to each label
    for i, (class_name, confidence) in enumerate(zip(ue_detections['class_name'], ue_detections.confidence))
])

# Display the annotated image
sv.plot_image(annotated_image)

# Path to the file where you will store the outputs
output_file = "car_positions.json"

# Prepare the output data
output_data = {
    "image_size": {"width": image_width, "height": image_height},
    "detections": []
}

# Add car detections data (coordinates and labels)
for idx, ue in enumerate(ue_corners, 1):  # Numbering from 1
    x_top_left, y_top_left, x_bottom_right, y_bottom_right, x_top_right, y_top_right, x_bottom_left, y_bottom_left = ue
    output_data["detections"].append({
        "car_id": idx,
        "coordinates": {
            "top_left": (x_top_left, y_top_left),
            "bottom_right": (x_bottom_right, y_bottom_right),
            "top_right": (x_top_right, y_top_right),
            "bottom_left": (x_bottom_left, y_bottom_left)
        }
    })

# Save the output data to the JSON file
with open(output_file, "w") as f:
    json.dump(output_data, f, indent=4)

print(f"Output saved to {output_file}")