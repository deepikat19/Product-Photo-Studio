
# Product Photo Studio

## Project Overview

Product Photo Studio is an AI-powered product image background editing application. It helps users remove the original background from product images and generate professional-looking product photographs with customizable backgrounds.

The application is built using Python and Flask, with background removal powered by the BRIA RMBG model through rembg.

## Features

- Upload multiple product images in one batch.
- Process up to 20 images per batch.
- Remove image backgrounds using AI-based segmentation.
- Choose between Studio and Solid background styles.
- Solid background presets:
  - White
  - Beige
  - Light Grey
  - Soft Blue
- Optional soft shadow effect.
- Square (1:1) and Portrait (4:5) aspect ratios.
- Standard and High resolution outputs.
- Automatic retry after temporary processing failures.
- Per-image success and failure reporting.
- Download processed images together in a ZIP file.
- Upload validation and error handling.
- Product preservation verification during image compositing.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| HTML | Frontend structure |
| CSS | User interface styling |
| JavaScript | Frontend interactions |
| Pillow | Image processing |
| NumPy | Pixel-level image verification |
| rembg | AI background removal |
| BRIA RMBG | Background segmentation model |
| pytest | Automated testing |

## Project Structure

```text
ProductPhotoStudio/
│
├── studio/
│   └── services/
│       └── image_processor.py
│
├── templates/
│   └── index.html
│
├── uploads/
├── outputs/
├── tests/
│   └── test_app.py
│
├── app.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone or copy the project

Open the project folder in VS Code.

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows CMD:

```cmd
venv\Scripts\activate
```

### 4. Install dependencies

```cmd
pip install -r requirements.txt
```

### 5. Run the application

```cmd
python app.py
```

### 6. Open in browser

Visit:

http://127.0.0.1:5000

## Running Automated Tests

Run the test suite using:

```cmd
python -m pytest tests/test_app.py -v
```

The tests cover application loading, batch uploads, invalid settings, upload limits, retry behaviour, cost-guard behaviour and partial batch failures.

## Cost Control

The application includes configurable per-run cost estimation and a maximum run-cost check for a future Vertex AI processing integration.

**Important:** Vertex AI integration is not enabled in the current local BRIA-based implementation. The configured cost values are estimates, not actual cloud billing guarantees.

## Current Implementation Status

- Local Flask application: Implemented.
- BRIA-based background removal: Implemented.
- Studio and solid backgrounds: Implemented.
- Image resizing and aspect ratios: Implemented.
- Batch processing and ZIP download: Implemented.
- Automated tests: Added.
- Vertex AI integration: Pending.
- Google Cloud Storage integration: Pending.

## Security Notes

- Do not upload API keys, passwords, service account JSON files or `.env` files to a public repository.
- Keep uploaded product images and generated outputs private.
- Use appropriate permissions when configuring cloud resources.

## Future Improvements

- Integrate Vertex AI image generation.
- Add Google Cloud Storage support.
- Implement actual per-image live progress updates.
- Improve processing history and user experience.

## Author

Developed as part of an AI Engineering Internship project.
