# A Deep Learning-Based System for Detecting AI-Generated Images

An end-to-end academic capstone web application for detecting and classifying images as **REAL** or **AI-GENERATED** using a **MobileNetV2 Convolutional Neural Network (Transfer Learning)**, **Python Flask REST API**, **SQLite Database**, and a clean modern **React.js Light-Mode UI**.

---

## 🏗️ Final Project Structure

```
AI_detector/
├── backend/
│   ├── app.py                          # Flask application factory, CORS, and blueprint registry
│   ├── config.py                       # App settings (SQLite DB path, upload limits, CORS)
│   ├── requirements.txt                # Python dependencies (Flask, TensorFlow, Pillow, etc.)
│   ├── database/
│   │   ├── __init__.py
│   │   ├── db.py                       # SQLite connection management & table initializer
│   │   ├── detector.db                 # Persistent SQLite database file
│   │   └── schema.sql                  # Database table definitions for scans and analytics
│   ├── ml/
│   │   ├── __init__.py
│   │   ├── data_loader.py              # Dataset loader, batching, caching, and data augmentation
│   │   ├── dataset_setup.py            # Dataset split partitioning & sample generation
│   │   ├── evaluate.py                 # Quantitative metrics evaluation & confusion matrix generator
│   │   ├── model_builder.py            # MobileNetV2 CNN transfer learning architecture
│   │   ├── model_loader.py             # Singleton manager for CNN model lifecycle & weights
│   │   ├── predictor.py                # Single image and batch inference interface
│   │   ├── preprocessor.py             # Pillow & NumPy [1, 224, 224, 3] RGB tensor normalization
│   │   └── train.py                    # Transfer learning training pipeline with EarlyStopping
│   ├── model/
│   │   ├── ai_detector_cnn.keras       # Trained MobileNetV2 transfer learning model weights
│   │   ├── confusion_matrix.png        # Academic confusion matrix heatmap
│   │   ├── evaluation_metrics.json     # Quantitative test metrics (Accuracy, Precision, F1)
│   │   ├── training_history.json       # Epoch-by-epoch loss and accuracy metrics
│   │   └── training_history.png        # Training vs. Validation accuracy/loss curves
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── health_routes.py            # /api/health and /api/ml/status endpoints
│   │   ├── history_routes.py           # /api/history, /api/history/<id>, /api/analytics
│   │   └── predict_routes.py           # /api/predict image upload, validation & inference
│   ├── services/
│   │   ├── __init__.py
│   │   ├── history_service.py          # SQLite database query and aggregation service
│   │   └── image_service.py            # Image file validation, secure renaming, and dimensions extraction
│   ├── tests/
│   │   ├── test_api.py                 # Backend API endpoint unit tests
│   │   ├── test_e2e.py                 # End-to-end upload, prediction, and SQLite persistence test
│   │   └── test_master_verification.py # 16-point master verification test suite
│   └── uploads/                        # Dedicated directory for user-uploaded images
├── dataset/
│   ├── train/
│   │   ├── REAL/                       # 150 Photographic training samples
│   │   └── AI_GENERATED/               # 150 AI-synthesis training samples
│   ├── val/
│   │   ├── REAL/                       # 35 Validation samples
│   │   └── AI_GENERATED/               # 35 Validation samples
│   └── test/
│       ├── REAL/                       # 35 Hold-out test samples
│       └── AI_GENERATED/               # 35 Hold-out test samples
├── frontend/
│   ├── public/
│   │   └── favicon.svg                 # Academic project favicon
│   ├── src/
│   │   ├── components/
│   │   │   ├── analytics/
│   │   │   │   └── AnalyticsCards.jsx  # Summary metrics cards & Real vs AI distribution bars
│   │   │   ├── common/
│   │   │   │   ├── Footer.jsx          # Academic capstone attribution footer
│   │   │   │   ├── Navbar.jsx          # Header navigation with live API pulse indicator
│   │   │   │   └── StatusBadge.jsx     # Status badge component (REAL / AI_GENERATED)
│   │   │   ├── history/
│   │   │   │   └── HistoryTable.jsx    # Scan logs table with search, timestamps, and deletion
│   │   │   ├── results/
│   │   │   │   └── ResultCard.jsx      # Classification verdict, confidence bar, and telemetry
│   │   │   └── upload/
│   │   │       ├── DropZone.jsx        # Drag-and-drop & file picker with format validation
│   │   │       └── ImagePreview.jsx    # Metadata inspector, dimension display, and reset
│   │   ├── pages/
│   │   │   ├── AboutPage.jsx           # Methodology documentation, CNN architecture & pipeline
│   │   │   ├── AnalyticsPage.jsx       # Aggregate detection metrics and performance statistics
│   │   │   ├── Dashboard.jsx           # Main analysis workspace (Upload, Preview, Results)
│   │   │   └── HistoryPage.jsx         # Full SQLite scan audit logs
│   │   ├── services/
│   │   │   └── api.js                  # Centralized REST API client for backend communication
│   │   ├── styles/
│   │   │   ├── App.css                 # Layout, grid, dropzone, table, and card styles
│   │   │   └── index.css               # Modern light-mode academic theme variables and reset
│   │   ├── App.jsx                     # Application state, tab router, and health polling
│   │   └── main.jsx                    # React 18 DOM mount point
│   ├── index.html                      # HTML5 entry point with Google Font (Inter)
│   ├── package.json                    # Frontend dependencies (React, Lucide, Vite)
│   └── vite.config.js                  # Vite bundler config with backend proxy
└── README.md                           # Comprehensive setup and execution guide
```

---

## ⚡ Quick Start: Commands to Run the Project

### 1. Run the Flask Backend
Open a terminal in the project root:
```bash
cd backend
python app.py
```
> The Flask API backend will start at `http://127.0.0.1:5000`, connect to `detector.db`, and preload the trained MobileNetV2 CNN model.

### 2. Run the React Frontend
Open a second terminal in the project root:
```bash
cd frontend
npm run dev
```
> The React development server will start at `http://localhost:3000` (or `http://localhost:5173`).

---

## 🧪 Testing Procedure

### Automated Test Suites
Run the automated unit, integration, and master verification test suites from the `backend/` directory:

1. **Master 16-Point Verification Test**:
   ```bash
   cd backend
   python -m unittest tests/test_master_verification.py
   ```
2. **End-to-End Upload & SQLite Persistence Test**:
   ```bash
   python -m unittest tests/test_e2e.py
   ```
3. **API Endpoint Unit Tests**:
   ```bash
   python -m unittest tests/test_api.py
   ```

### Manual Testing in the Browser
1. Open `http://localhost:3000` in your web browser.
2. Verify the top-right navbar indicator shows **"🟢 API Connected"**.
3. Under **"1. Select or Upload Image"**, either:
   - Drag and drop any image (`.png`, `.jpg`, `.jpeg`, `.webp`), OR
   - Click the dropzone to select a file, OR
   - Click **"Sample Real Photo"** or **"Sample AI Artifact"** preset buttons.
4. Click **"Analyze Image"**.
5. Observe the loading state spinner.
6. Verify the **Result Card** appears displaying:
   - Classification verdict (**REAL PHOTOGRAPH** or **AI-GENERATED IMAGE**)
   - Dynamic confidence percentage with animated progress bar
   - Decision threshold ($\tau = 0.50$) and raw sigmoid probability ($\hat{y}$)
   - Assigned SQLite Scan ID.
7. Click the **"Scan History"** tab in the navbar to confirm the scan record appears with timestamp, dimensions, and delete button.
8. Click the **"Analytics"** tab to view the live distribution ratio meter and aggregate statistics.

---

## ⚠️ Known Limitations & Future Work

1. **Resolution Downsampling**: High-resolution images (e.g. 4K/8K) are bilinearly downsampled to $224 \times 224$ pixels to match standard CNN tensor dimensions. Very fine sub-pixel frequency patterns from diffusion models may experience slight compression during downsampling.
2. **Adversarial Post-Processing**: Aggressive JPEG re-compression (quality $< 30$) or heavy spatial blurring applied to an AI image can smooth out GAN checkerboard artifacts.
3. **Future Extension**: Multi-scale feature extraction (combining spatial CNN features with Frequency Domain / Discrete Cosine Transform analysis) can be incorporated for multi-generator attribution (e.g. distinguishing Stable Diffusion vs. Midjourney vs. DALL-E).
