"""Build script for creating Windows executable."""
import os
import subprocess
import sys
from pathlib import Path


def main():
    """Build the Windows executable using PyInstaller."""
    # Get project root
    project_root = Path(__file__).parent
    
    # Entry point
    entry_point = project_root / "ecm" / "cli.py"
    
    # Data files to include
    data_files = [
        # Textual CSS styles
        (str(project_root / "ecm" / "ui" / "styles"), "ecm/ui/styles"),
        # Config template
        (str(project_root / "config.yaml"), "."),
        # Env template
        (str(project_root / ".env.example"), "."),
    ]
    
    # Build add-data arguments
    add_data_args = []
    for src, dest in data_files:
        if os.path.exists(src):
            add_data_args.extend(["--add-data", f"{src};{dest}"])
    
    # Hidden imports for dynamic imports
    hidden_imports = [
        "ecm.ui.screens.dashboard",
        "ecm.ui.screens.documents",
        "ecm.ui.screens.statistics",
        "ecm.ui.screens.tasks",
        "ecm.ui.screens.logs",
        "ecm.ui.screens.search",
        "ecm.ui.screens.tags",
        "ecm.ui.screens.settings",
        "ecm.ui.widgets.navbar",
    ]
    
    hidden_import_args = []
    for hi in hidden_imports:
        hidden_import_args.extend(["--hidden-import", hi])
    
    # PyInstaller command
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", "ecm",
        "--console",  # TUI needs console
        "--onedir",   # Faster startup than onefile
        "--noconfirm",
        "--clean",
        *add_data_args,
        *hidden_import_args,
        str(entry_point),
    ]
    
    print("Building executable...")
    print(f"Command: {' '.join(cmd)}")
    
    result = subprocess.run(cmd, cwd=str(project_root))
    
    if result.returncode == 0:
        print("\n✅ Build successful!")
        print(f"Executable location: {project_root / 'dist' / 'ecm' / 'ecm.exe'}")
        print("\nTo run: dist\\ecm\\ecm.exe")
    else:
        print("\n❌ Build failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
