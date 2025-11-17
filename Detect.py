import cv2
import pytesseract
import numpy as np
import json
import os
from collections import Counter

# Set the path to Tesseract executable
# Update this path based on your Tesseract installation:
# Windows default: r'C:\Program Files\Tesseract-OCR\tesseract.exe'
# Windows alternate: r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe'
# Uncomment the line below and update the path if needed
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Step 1: Load and preprocess the image
image_path = 'Blockdiagram.png'
image = cv2.imread(image_path)
if image is None:
    raise ValueError("Image not found or unable to load.")

# Clear previous output file if it exists
output_file = 'extracted_elements.json'
if os.path.exists(output_file):
    os.remove(output_file)

# Convert to grayscale
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# Step 2: Apply Gaussian blur to reduce noise
blurred = cv2.GaussianBlur(gray, (5, 5), 0)

# Step 3: Use adaptive thresholding for better edge detection
edges = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                               cv2.THRESH_BINARY_INV, 11, 2)

# Step 4: Morphological operations to refine contour detection
kernel = np.ones((3, 3), np.uint8)
morphed_edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)

# Step 5: Detect contours (blocks) for shapes and arrows
contours, _ = cv2.findContours(morphed_edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

# Define the list of peripherals to look for
peripherals_list = ['UART', 'I2C', 'SPI', 'Timer', 'USB', 'GPS', 'SWD']

# Function to categorize detected peripherals using basic NLP techniques
def categorize_peripheral(text):
    """Categorize detected peripherals using basic NLP techniques."""
    text = text.lower()  # Convert to lowercase for easier matching
    categorized_peripherals = []
    
    for peripheral in peripherals_list:
        if peripheral.lower() in text:
            categorized_peripherals.append(peripheral)
    
    return categorized_peripherals

# Function to clean and validate extracted text
def clean_text(text):
    """Clean and validate extracted text."""
    text = text.replace('\u2018', '').replace('\u2019', '').strip()
    return text

# Function to detect arrows based on contour approximation
def detect_arrows(contour):
    shape = "unidentified"
    peri = cv2.arcLength(contour, True)
    approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
    
    if len(approx) == 7:
        shape = "single_arrow"
    elif len(approx) == 10:
        shape = "double_arrow"
    
    return shape

# Function to merge contours that are very close to each other (possible overlapping text)
def merge_contours(contours, threshold=10):
    """Merge contours that are very close to each other to avoid duplicate detection."""
    merged_contours = []
    used_contours = set()

    for i, contour in enumerate(contours):
        if i in used_contours:
            continue

        x, y, w, h = cv2.boundingRect(contour)
        merged = False

        # Check proximity of contours
        for j, other_contour in enumerate(contours):
            if i == j or j in used_contours:
                continue
            x2, y2, w2, h2 = cv2.boundingRect(other_contour)
            
            if abs(x - x2) < threshold and abs(y - y2) < threshold:
                # Merge the two contours
                x_min = min(x, x2)
                y_min = min(y, y2)
                x_max = max(x + w, x2 + w2)
                y_max = max(y + h, y2 + h2)
                
                # Create a new merged contour
                new_contour = np.array([[[x_min, y_min]], [[x_max, y_max]]])
                merged_contours.append(new_contour)
                used_contours.update([i, j])
                merged = True
                break

        if not merged:
            merged_contours.append(contour)

    return merged_contours

# Apply merging to avoid overlapping detections
contours = merge_contours(contours, threshold=15)

# Step 6: Extract text from blocks and categorize
detected_peripherals = []
detected_text_regions = []  # To store detected text regions and avoid duplicates
data_flow = []
power_requirements = []

for contour in contours:
    x, y, w, h = cv2.boundingRect(contour)

    # Ensure ROI does not exceed image boundaries with padding
    roi_x_start = max(x - 5, 0)
    roi_y_start = max(y - 5, 0)
    roi_x_end = min(x + w + 5, image.shape[1])
    roi_y_end = min(y + h + 5, image.shape[0])

    # Extract ROI only if it is valid
    if roi_x_start < roi_x_end and roi_y_start < roi_y_end:
        roi = image[roi_y_start:roi_y_end, roi_x_start:roi_x_end]  # Add padding around the block

        try:
            # Detect arrows
            arrow = detect_arrows(contour)
            
            # Rotate the image to correct text orientation if necessary
            custom_oem_psm = r'--oem 3 --psm 6'  # Adjust as needed
            text = pytesseract.image_to_string(roi, config=custom_oem_psm).strip()
            text = clean_text(text)
            
            # Avoid counting the same text twice (e.g., same ROI detected multiple times)
            if text and text not in detected_text_regions:
                detected_text_regions.append(text)  # Mark this text as processed
                
                # Categorize peripherals based on the extracted text
                categorized_peripherals = categorize_peripheral(text)
                detected_peripherals.extend(categorized_peripherals)  # Store detected peripherals
                
                # Analyze for data flow information
                if 'data' in text.lower():
                    data_flow.append(text)
                
                # Identify power requirements
                if 'power' in text.lower() or 'battery' in text.lower():
                    power_requirements.append(text)

        except Exception as e:
            print(f"Error processing ROI at ({x}, {y}, {w}, {h}): {e}")

# Count occurrences of each detected peripheral
peripheral_counts = Counter(detected_peripherals)

# Prepare data for JSON output
output_data = {
    "detected_peripherals": {peripheral: count for peripheral, count in peripheral_counts.items()},
    "data_flow": list(set(data_flow)),  # Remove duplicates
    "power_requirements": list(set(power_requirements))  # Remove duplicates
}

# Write detected elements and their counts to JSON file
with open(output_file, 'w') as file:
    json.dump(output_data, file, indent=2)

print("Extraction completed. Check 'extracted_elements.json' for results.")
