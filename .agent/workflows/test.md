---
description: Run all tests for the application
---

# Test Workflow

## Prerequisites
1. Ensure Python 3.10+ is installed
2. Ensure virtual environment is activated
3. Ensure dev dependencies are installed

## Steps

// turbo
1. Install test dependencies:
```powershell
pip install pytest pytest-asyncio pytest-cov
```

// turbo
2. Run all unit tests:
```powershell
pytest tests/ -v
```

// turbo
3. Run tests with coverage:
```powershell
pytest tests/ --cov=ecm --cov-report=html
```

## Run Specific Tests

// turbo
- API tests only:
```powershell
pytest tests/test_api.py -v
```

// turbo
- Model tests only:
```powershell
pytest tests/test_models.py -v
```

// turbo
- UI tests only:
```powershell
pytest tests/test_ui.py -v
```
