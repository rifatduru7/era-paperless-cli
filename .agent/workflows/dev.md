---
description: Run the application in development mode
---

# Development Workflow

## Prerequisites
1. Ensure Python 3.10+ is installed
2. Ensure virtual environment is activated

## Steps

// turbo
1. Activate virtual environment (Windows):
```powershell
.\venv\Scripts\Activate.ps1
```

// turbo
2. Install dependencies:
```powershell
pip install -r requirements.txt
```

// turbo
3. Install package in development mode:
```powershell
pip install -e .
```

// turbo
4. Run the application:
```powershell
python -m ecm
```

## Alternative Commands

// turbo
- Run with specific screen:
```powershell
ecm --screen dashboard
```

// turbo
- Run in debug mode:
```powershell
ecm --debug
```
