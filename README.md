# AI-Based Image Detection and Verification System

An AI-powered web application designed to classify images as **REAL** or **AI-GENERATED** using deep learning. The project has also been extended to support video analysis, broadening its functionality from static image detection to video content analysis.

📌 Project Overview

The AI-Based Image, Video Detection and Verification System is a web-based application designed to identify whether an image or video is REAL or AI-GENERATED using Artificial Intelligence and Deep Learning techniques.

The system uses a trained Convolutional Neural Network (CNN) model to analyze uploaded images and provides prediction results. It also supports video analysis to help users identify potentially AI-generated or manipulated visual content.

The application provides a user-friendly interface built with React and a Flask backend that handles requests and AI model predictions.

🎯 Project Objective

The main objective of this project is to develop an intelligent detection system that helps users verify the authenticity of digital visual content and identify potentially AI-generated images and videos.

### Extended Functionality

The initial system focused on image detection. It was subsequently extended to incorporate video analysis, allowing the system to process video content in addition to images.

## ✨ Key Features

- **AI Image Detection:** Identifies whether an uploaded image is real or AI-generated.
- **Video Detection:** Supports video uploads and analyzes visual content.
- **Deep Learning Model:** Uses a trained CNN model for image classification.
- **Instant Prediction:** Displays detection results after analysis.
- **Confidence Score:** Provides prediction confidence where supported by the model.
- **User-Friendly Interface:** Simple and interactive React-based frontend.
- **Backend Integration:** Flask API handles image and video analysis requests.
- **Analytics Dashboard:** Displays detection statistics and analysis information.
- **Detection History:** Helps users review previous analysis results.
- **Responsive Design:** Provides an accessible interface across different screen sizes.

## 🛠️ Technology Stack

### Frontend
- React.js
- Vite
- JavaScript
- HTML5
- CSS3

### Backend
- Python
- Flask
- REST API

### Artificial Intelligence & Machine Learning
- TensorFlow
- Keras
- Convolutional Neural Network (CNN)
- Deep Learning
- Image Processing

### Development Tools
- Visual Studio Code
- Git
- GitHub
- Python Virtual Environment
- Node.js and npm

## 🏗️ System Architecture

The system follows a frontend-backend architecture integrated with a deep learning model.

### Workflow

1. **User:** Uploads an image or video through the web application.
2. **Frontend (React.js):** Accepts the uploaded file and sends it to the backend.
3. **Backend (Flask):** Receives the file and processes the analysis request.
4. **AI Model (CNN):** Analyzes the image or video frames and predicts whether the content is REAL or AI-GENERATED.
5. **Prediction Result:** The backend returns the analysis result to the frontend.
6. **Display:** The frontend displays the prediction and available confidence information to the user.

### Architecture Flow

User → React Frontend → Flask Backend → CNN Model → Prediction → Result Display
## 📸 Application Screenshots

### 1. Home Page
![Home Page](screenshots/Homepage.jpeg)

### 2. Image Detection
![Image Detection](screenshots/imagedetection.jpeg)

### 3. Video Detection
![Image Detection](screenshots/videodetection.jpeg)

### 4. Analytics Dashboard
![Analytics Dashboard](screenshots/analytics_database.jpeg)


## 📂 Project Folder Structure

```text
AI_detector/
│
├── backend/
│   ├── database/
│   ├── ml/
│   ├── model/
│   ├── routes/
│   ├── scratch/
│   ├── services/
│   ├── tests/
│   ├── uploads/
│   ├── app.py
│   ├── config.py
│   └── requirements.txt
│
├── data/
│   └── raw/
│       ├── ai_generated/
│       └── real/
│
├── dataset/
│   ├── train/
│   ├── test/
│   ├── val/
│   └── community_test/
│
├── frontend/
│   ├── public/
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── services/
│       └── styles/
│
├── screenshots/
│
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

Follow these steps to set up the project on your local machine.

### 1. Clone the Repository

```bash
git clone https://github.com/harshapriyamannepalli-cell/AI-Based-Image-Detection-and-Verification-System.git
```

### 2. Navigate to the Project Folder

```bash
cd AI-Based-Image-Detection-and-Verification-System
```

### 3. Set Up the Python Backend

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```bash
.venv\Scripts\activate
```

Install the backend dependencies:

```bash
pip install -r backend/requirements.txt
```

### 4. Set Up the React Frontend

Navigate to the frontend folder:

```bash
cd frontend
```

Install the required packages:

```bash
npm install
```
## ▶️ How to Run the Application

The application requires two separate terminals to run the backend and frontend.

### 1. Start the Backend Server

Open the first terminal in the project root directory and activate the virtual environment:

```bash
.venv\Scripts\activate
```

Run the Flask application:

```bash
python backend/app.py
```

### 2. Start the Frontend Server

Open a second terminal and navigate to the frontend folder:

```bash
cd frontend
```

Start the React development server:

```bash
npm run dev
```

### 3. Open the Application

Open the local URL displayed in the frontend terminal in your web browser.