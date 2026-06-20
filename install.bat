@echo off
echo Installing FA Detector System...

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed. Please install Python 3.8+ from python.org
    pause
    exit /b 1
)

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Upgrade pip
python -m pip install --upgrade pip

REM Install Python packages (without pygraphviz)
echo Installing Python packages...
pip install opencv-python pytesseract pillow numpy graphviz scikit-image imutils networkx matplotlib

echo.
echo ==========================================
echo Installation complete!
echo ==========================================
echo.
echo Manual steps required:
echo 1. Install Tesseract OCR from:
echo    https://github.com/UB-Mannheim/tesseract/wiki
echo    Add to PATH during installation!
echo.
echo 2. Install Graphviz from:
echo    https://graphviz.org/download/
echo    Add to PATH during installation!
echo.
echo To activate the virtual environment:
echo    venv\Scripts\activate.bat
echo.
echo To run the system:
echo    python main.py
echo.
pause