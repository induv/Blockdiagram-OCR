# Import necessary libraries
import keras_ocr
import matplotlib.pyplot as plt
import cv2
import os

# Define the path to the uploaded image
# Update this path to point to your block diagram image
image_path = "Blockdiagram.png"

if not os.path.exists(image_path):
    raise FileNotFoundError(f"Image not found at {image_path}. Please ensure the image file is in the same directory.")

# Initialize the Keras-OCR pipeline
pipeline = keras_ocr.pipeline.Pipeline()

# Read the image using keras-ocr's tools
image = keras_ocr.tools.read(image_path)

# Recognize text from the image using the OCR pipeline
prediction_groups = pipeline.recognize([image])

# Display the original image
plt.figure(figsize=(10, 10))
plt.imshow(image)
plt.title("Original Block Diagram")
plt.axis('off')
plt.show()

# Draw the detected text and bounding boxes on the image
image_with_boxes = keras_ocr.tools.drawAnnotations(image=image, predictions=prediction_groups[0])

# Display the image with bounding boxes and detected text
plt.figure(figsize=(10, 10))
plt.imshow(image_with_boxes)
plt.title("Detected Text and Bounding Boxes")
plt.axis('off')
plt.show()

# Print the extracted text along with their bounding boxes
print("Detected text and bounding box coordinates:\n")
print("=" * 60)
print("KERAS-OCR EXTRACTION RESULTS (High Accuracy)")
print("=" * 60)
for i, (text, box) in enumerate(prediction_groups[0], 1):
    print(f"{i}. Text: '{text}'")
    print(f"   Location: {box}\n")
print("=" * 60)
print(f"Total elements detected: {len(prediction_groups[0])}")
