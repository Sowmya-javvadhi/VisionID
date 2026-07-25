# 🪪 VisionID

## AI-Powered Aadhaar Information Extraction System

VisionID is an OCR-based document intelligence application that extracts important Aadhaar details from Aadhaar card images using Computer Vision, OCR, and intelligent parsing.

---

## 🚀 Features

- Aadhaar image upload
- Image quality validation
- Rotation correction
- OCR-based text extraction
- Aadhaar field extraction
- JSON output generation
- OCR confidence analysis
- Streamlit-based interactive UI

---

## 🛠️ Tech Stack

- Python
- Streamlit
- OpenCV
- EasyOCR
- Pillow
- NumPy

---

## 📂 Project Structure
VisionID/

│
├── app.py
├── ocr_utils.py
├── parser.py
├── validator.py
├── document_detector.py
├── layout_analyzer.py
├── preprocessing.py
│
├── assets/
│ ├── screenshots/
│ ├── VisionID_Project_Presentation.pdf
│ └── VisionID_Project_Presentation.pptx
│
├── outputs/
│ └── sample_output.json
│
├── sample_images/
│
├── requirements.txt
└── README.md
---

# 🏗️ System Architecture
          User Uploads Image
                  |
                  ↓
          Image Quality Check
                  |
                  ↓
            OCR Processing
                  |
                  ↓
          Layout Analysis
                  |
                  ↓
       Aadhaar Document Detection
                  |
                  ↓
         Intelligent Parser
                  |
                  ↓
          Structured JSON Output
---

# ⚙️ Installation

Clone the repository:

            git clone <repository-url>

Navigate to the project folder:

            cd VisionID

Create virtual environment:

            python -m venv venv

Activate environment:

            Windows
            venv\Scripts\activate

Install dependencies:

            pip install -r requirements.txt

▶️ Running the Application

Run Streamlit:

            streamlit run app.py

The application will open in your browser.

## Project Documentation

[View VisionID PDF](assets/VisionID.pdf)

## Version 1 Scope

VisionID v1 currently supports:

✅ Standard Aadhaar card images
✅ Front-side Aadhaar extraction
✅ JPG / JPEG / PNG inputs
✅ Clear medium-to-high resolution images

## Future Work

Future versions will focus on:

Deep Learning-based document detection
Layout-aware information extraction
QR verification
Support for multiple identity documents

## Built With

Python • Streamlit • OpenCV • EasyOCR
