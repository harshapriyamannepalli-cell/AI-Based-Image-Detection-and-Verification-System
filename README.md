# AI-Based Image Detection and Verification System

An AI-powered web application designed to classify images as **REAL** or **AI-GENERATED** using deep learning. The project has also been extended to support video analysis, broadening its functionality from static image detection to video content analysis.

## 🚀 Project Overview

The AI-Based Image Detection and Verification System leverages deep learning techniques to analyze visual media and identify whether content is real or AI-generated.

The application provides an interactive web interface, backend APIs for media analysis, detection results, scan history, and analytics.

### Extended Functionality

The initial system focused on image detection. It was subsequently extended to incorporate video analysis, allowing the system to process video content in addition to images.

## ✨ Features

- **Image Detection:** Classifies images as REAL or AI-GENERATED.
- **Video Analysis:** Extended functionality for video content detection.
- **Deep Learning:** Uses a CNN-based detection model with MobileNetV2 transfer learning for image analysis.
- **REST API:** Flask-based backend for application communication.
- **Interactive Frontend:** React-based interface for media uploads and displaying results.
- **Scan History:** Stores and retrieves detection records.
- **Analytics Dashboard:** Displays scan statistics and detection summaries.
- **Image Validation:** Validates uploaded image files and processes them for inference.
- **Model Evaluation:** Includes evaluation metrics and training visualizations.

## 🛠️ Technologies Used

| Component | Technologies |
|---|---|
| Programming Language | Python |
| Deep Learning | TensorFlow, Keras |
| Model Architecture | MobileNetV2, CNN |
| Backend | Flask, REST API |
| Frontend | React.js, Vite |
| Database | SQLite |
| Image Processing | Pillow, NumPy |
| Version Control | Git, GitHub |

## 🏗️ Project Structure

```text
AI_detector/
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── requirements.txt
│   ├── database/
│   ├── ml/
│   ├── model/
│   ├── routes/
│   ├── services/
│   ├── tests/
│   └── uploads/
├── dataset/
│   ├── train/
│   ├── val/
│   └── test/
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/harshapriyamannepalli-cell/AI-Image-Detection-System.git
cd AI-Image-Detection-System
```

### 2. Set Up the Python Environment

```bash
python -m venv .venv
```

Activate the environment:

**Windows:**

```bash
.venv\Scripts\activate
```

### 3. Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 4. Run the Backend

```bash
python app.py
```

### 5. Run the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL displayed by Vite in your browser.

## 🧪 Testing

The project includes automated testing for backend APIs and end-to-end functionality.

Example test commands:

```bash
cd backend
python -m unittest tests/test_api.py
python -m unittest tests/test_e2e.py
python -m unittest tests/test_master_verification.py
```

## 📸 Screenshots

Screenshots of the application's interface and detection results can be added here.

<!-- Add screenshots below -->
<!-- ![Image Detection](screenshots/image-detection.png) -->
<!-- ![Video Detection](screenshots/video-detection.png) -->

## ⚠️ Limitations

- Detection accuracy may vary depending on image quality and the generative model used.
- Resizing high-resolution images may affect the visibility of subtle image artifacts.
- Compression, blurring, and other image transformations may affect detection performance.
- Video detection performance depends on the implementation of the video analysis pipeline.

## 🔮 Future Enhancements

- Improve detection accuracy across different image-generation models.
- Explore video frame analysis and temporal feature extraction.
- Investigate frequency-domain features.
- Expand the dataset with more diverse real and AI-generated samples.
- Improve performance and scalability for larger media uploads.

## 👩‍💻 Project

Developed as an academic project exploring deep learning-based detection and verification of AI-generated visual content.