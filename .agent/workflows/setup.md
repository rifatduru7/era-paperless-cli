---
description: Initial project setup for new developers
---

# Project Setup Workflow

## Prerequisites
1. Python 3.10+ installed
2. Git installed

## Steps

// turbo
1. Clone the repository (if not already done):
```powershell
git clone https://github.com/palmiyeglobal/era-cloud-monitor.git
cd era-cloud-monitor
```

// turbo
2. Create virtual environment:
```powershell
python -m venv venv
```

// turbo
3. Activate virtual environment:
```powershell
.\venv\Scripts\Activate.ps1
```

// turbo
4. Upgrade pip:
```powershell
python -m pip install --upgrade pip
```

// turbo
5. Install all dependencies:
```powershell
pip install -r requirements.txt
```

// turbo
6. Install development dependencies:
```powershell
pip install -r requirements-dev.txt
```

// turbo
7. Install package in editable mode:
```powershell
pip install -e .
```

8. Create your environment file:
```powershell
Copy-Item .env.example .env
```

9. Edit `.env` file and set your Paperless-ngx API credentials:
```
PAPERLESS_API_URL=http://your-server:8080/api/
PAPERLESS_API_TOKEN=your-api-token-here
```

// turbo
10. Verify installation:
```powershell
ecm --version
```

## Configuration

The application uses a `config.yaml` file for settings. Default values are provided but can be customized.

## Troubleshooting

- If you get module not found errors, ensure venv is activated
- If API connection fails, verify your PAPERLESS_API_URL and TOKEN in .env
- For UI issues, ensure your terminal supports Unicode and colors
