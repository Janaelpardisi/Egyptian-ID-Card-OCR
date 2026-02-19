# Egyptian ID OCR — AI-Powered Identity Extraction

<p align="center">
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white"/>
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/YOLO-00FFFF?style=for-the-badge&logo=yolo&logoColor=black"/>
  <img src="https://img.shields.io/badge/EasyOCR-FF6B6B?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white"/>
  <a href="https://github.com/Janaelpardisi/Egyptian-ID-Card-OCR"><img src="https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github&logoColor=white"/></a>
</p>

> **Automatically detect, crop, and extract structured data from Egyptian National ID cards using YOLO object detection and EasyOCR — served via a modern FastAPI backend with a clean, professional web interface.**

---

## Features

| Feature | Description |
|---------|-------------|
| 🔍 **ID Card Detection** | YOLO model detects and crops the ID card region from any photo |
| 🧩 **Field Detection** | A second YOLO model locates firstName, lastName, address, and NID fields |
| 📝 **Arabic OCR** | EasyOCR extracts Arabic text from each detected field with high accuracy |
| 🔢 **NID Decoder** | Decodes the 14-digit National ID to reveal birth date, governorate, and gender |
| ⚡ **FastAPI Backend** | REST API with auto-generated Swagger docs and ReDoc |
| 🌐 **Modern Web UI** | Drag-and-drop interface with dark theme and real-time feedback |

---

## Extracted Information

From a single ID card image the system returns:

- **First Name** & **Last Name** (Arabic)
- **Full Name**
- **14-Digit National ID Number**
- **Home Address** (Arabic)
- **Date of Birth** — decoded from the ID
- **Governorate** — decoded from the ID
- **Gender** — decoded from the ID

---

## Tech Stack

- **Backend** — [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/)
- **Detection** — [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) (custom-trained models)
- **OCR** — [EasyOCR](https://github.com/JaidedAI/EasyOCR) (Arabic language)
- **Image Processing** — [OpenCV](https://opencv.org/) + [Pillow](https://pillow.readthedocs.io/)
- **Frontend** — Vanilla HTML / CSS / JavaScript (no frameworks)

---

## Project Structure

```
OCR_Egyptian_ID/
├── main.py                  # FastAPI application & API routes
├── ocr_pipeline.py          # Core OCR logic (detection + extraction + decoding)
├── requirements.txt         # Python dependencies
│
├── static/
│   ├── index.html           # Main web interface
│   ├── css/style.css        # Premium dark-theme styling
│   └── js/app.js            # Frontend drag-drop & API logic
│
├── detect_id_card.pt        # YOLO model — ID card detection
├── detect_odjects.pt        # YOLO model — field detection
├── detect_id.pt             # YOLO model — digit recognition
├── easyocr_models/          # Cached EasyOCR model weights
└── temp/                    # Temporary upload storage (auto-cleaned)
```

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Janaelpardisi/Egyptian-ID-Card-OCR.git
cd Egyptian-ID-Card-OCR
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. Open in your browser

```
http://localhost:8000
```

---

## API Reference

The REST API is fully documented via Swagger UI.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | `GET` | Serves the web interface |
| `/api/extract` | `POST` | Upload an ID card image → returns extracted data (JSON) |
| `/api/health` | `GET` | Health check |
| `/docs` | `GET` | Interactive Swagger UI |
| `/redoc` | `GET` | ReDoc API documentation |

### Example Response — `/api/extract`

```json
{
  "success": true,
  "data": {
    "first_name": "جنا",
    "second_name": "البرديسي",
    "full_name": "جنا البرديسي",
    "national_id": "30001011234567",
    "address": "القاهرة، مصر",
    "birth_date": "2000-01-01",
    "governorate": "Cairo",
    "gender": "Female"
  }
}
```

---

## Acknowledgements

- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) — object detection framework
- [EasyOCR](https://github.com/JaidedAI/EasyOCR) — multilingual OCR engine
- [FastAPI](https://fastapi.tiangolo.com/) — modern Python web framework

---

## Contact

**Jana Ashraf El-Pardisi**

[![GitHub](https://img.shields.io/badge/GitHub-Janaelpardisi-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Janaelpardisi)
[![Email](https://img.shields.io/badge/Email-janaelpardisi%40gmail.com-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:janaelpardisi@gmail.com)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Jana%20Ashraf%20El--Pardisi-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/jana-ashraf-elpardisi)

---

<p align="center">Made with Jana ❤️ — Egyptian ID OCR</p>
