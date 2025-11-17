# Block Diagram OCR Extraction

This project uses Keras-OCR and OpenCV to automatically extract text and components from block diagram images.

## Features

- Text detection and recognition from block diagrams using Keras-OCR
- Component detection using OpenCV contour analysis
- Peripheral identification (UART, I2C, SPI, Timer, USB, GPS, etc.)
- Automatic extraction of elements to JSON format

## Installation

### Prerequisites

- Python 3.7 or higher
- Tesseract OCR engine (required for `Detect.py`)

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd BlockDiagram
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. **Install Tesseract OCR** (required for Detect.py):
   - **Windows**: Download from [GitHub Tesseract releases](https://github.com/UB-Mannheim/tesseract/wiki)
   - **Linux**: `sudo apt-get install tesseract-ocr`
   - **macOS**: `brew install tesseract`

4. After installing Tesseract, update the path in the Python scripts if needed.

## Usage

### Using Keras-OCR (Recommended - Best Accuracy)

```bash
python keras.py
```

This will:
- Load `Blockdiagram.png`
- Recognize text using Keras-OCR pipeline with superior accuracy
- Display the original image
- Show detected text with bounding boxes
- Print extracted text coordinates

**Keras-OCR provides significantly better accuracy for block diagram text recognition.**

### Using OpenCV + Tesseract (Legacy)

```bash
python Detect.py
```

This will:
- Detect block components using contour analysis
- Extract text using Tesseract OCR
- Identify peripherals (UART, I2C, SPI, etc.)
- Save results to `extracted_elements.json`

**Note**: Tesseract accuracy is lower. Use Keras-OCR (`keras.py`) for better results.

## Accuracy Comparison

- **Keras-OCR**: Superior accuracy for block diagrams, better text recognition
- **Tesseract**: Lower accuracy, use as alternative only

**Recommendation**: Use `keras.py` for best results.

If Tesseract is installed in a non-standard location, update the path in the Python files:

```python
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

## Input Files

- `Blockdiagram.png` - Your block diagram image (place in the same directory)

## Output

- Console output with detected text and coordinates
- `extracted_elements.json` - JSON file with detected components and peripherals
- Visual display of detected text and bounding boxes

## Files

- `keras.py` - Keras-OCR based text detection
- `Detect.py` - OpenCV + Tesseract based detection
- `requirements.txt` - Python dependencies
- `README.md` - This file

## Requirements

- opencv-python
- pytesseract
- keras-ocr
- numpy
- matplotlib
- Pillow


## Troubleshooting

**Issue**: Tesseract not found
- **Solution**: Install Tesseract and update the path in the Python files

**Issue**: Image not found
- **Solution**: Ensure `Blockdiagram.png` is in the same directory as the scripts

**Issue**: Keras-OCR model download fails
- **Solution**: Check internet connection and ensure sufficient disk space for model files

