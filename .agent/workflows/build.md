---
description: Build and package the application for distribution
---

# Build Workflow

## Prerequisites
1. Ensure Python 3.10+ is installed
2. Ensure virtual environment is activated
3. Ensure all tests pass

## Steps

// turbo
1. Install build tools:
```powershell
pip install build twine
```

// turbo
2. Clean previous builds:
```powershell
Remove-Item -Recurse -Force dist/, build/, *.egg-info -ErrorAction SilentlyContinue
```

// turbo
3. Build the package:
```powershell
python -m build
```

// turbo
4. Verify the build:
```powershell
twine check dist/*
```

## Creating Executable (Optional)

// turbo
1. Install PyInstaller:
```powershell
pip install pyinstaller
```

// turbo
2. Create standalone executable:
```powershell
pyinstaller --onefile --name ecm ecm/__main__.py
```

The executable will be in `dist/ecm.exe`
