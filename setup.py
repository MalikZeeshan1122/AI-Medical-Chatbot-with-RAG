#!/usr/bin/env python
"""
AI Doctor VoiceBot - Setup Script
This script helps users setup their environment for the AI Doctor VoiceBot.
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

    @staticmethod
    def supports_color():
        """Check if the terminal supports color output"""
        plat = platform.system()
        supported_platform = plat != 'Windows' or 'ANSICON' in os.environ
        is_a_tty = hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()
        return supported_platform and is_a_tty

def colored_print(text, color):
    """Print text with color if supported"""
    if Colors.supports_color():
        print(f"{color}{text}{Colors.ENDC}")
    else:
        print(text)

def check_python_version():
    """Check if Python version is 3.8+"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        colored_print(f"Python {version.major}.{version.minor} detected. Python 3.8+ is required.", Colors.FAIL)
        return False
    colored_print(f"✅ Python {version.major}.{version.minor} detected", Colors.GREEN)
    return True

def create_virtual_env():
    """Create a virtual environment"""
    try:
        if not Path(".venv").exists():
            colored_print("Creating virtual environment...", Colors.BLUE)
            subprocess.run([sys.executable, "-m", "venv", ".venv"], check=True)
            colored_print("✅ Virtual environment created", Colors.GREEN)
        else:
            colored_print("✅ Virtual environment already exists", Colors.GREEN)
        
        # Provide activation instructions
        colored_print("\nTo activate the virtual environment:", Colors.BOLD)
        if platform.system() == "Windows":
            colored_print("    .venv\\Scripts\\activate", Colors.BLUE)
        else:
            colored_print("    source .venv/bin/activate", Colors.BLUE)
            
        return True
    except Exception as e:
        colored_print(f"Failed to create virtual environment: {str(e)}", Colors.FAIL)
        return False

def install_dependencies():
    """Install Python dependencies"""
    try:
        colored_print("\nInstalling Python dependencies...", Colors.BLUE)
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        colored_print("✅ Python dependencies installed", Colors.GREEN)
        return True
    except Exception as e:
        colored_print(f"Failed to install dependencies: {str(e)}", Colors.FAIL)
        return False

def check_ffmpeg():
    """Check if FFmpeg is installed"""
    try:
        if platform.system() == 'Windows':
            subprocess.run(['where', 'ffmpeg'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        else:
            subprocess.run(['which', 'ffmpeg'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        colored_print("✅ FFmpeg detected", Colors.GREEN)
        return True
    except (subprocess.SubprocessError, FileNotFoundError):
        colored_print("\nFFmpeg not found. This is required for audio processing.", Colors.WARNING)
        colored_print("Installation instructions:", Colors.BOLD)
        if platform.system() == "Windows":
            colored_print("    Download from https://ffmpeg.org/download.html and add to PATH", Colors.BLUE)
        elif platform.system() == "Darwin":  # macOS
            colored_print("    brew install ffmpeg", Colors.BLUE)
        else:  # Linux
            colored_print("    sudo apt update && sudo apt install ffmpeg", Colors.BLUE)
        return False

def check_pyttsx3():
    """Check if pyttsx3 is installed"""
    try:
        import importlib
        importlib.import_module('pyttsx3')
        colored_print("✅ pyttsx3 detected (offline speech available)", Colors.GREEN)
        return True
    except ImportError:
        colored_print("\npyttsx3 not found. This is useful for offline text-to-speech capability.", Colors.WARNING)
        colored_print("You can install it with:", Colors.BOLD)
        colored_print("    pip install pyttsx3", Colors.BLUE)
        return False

def create_env_file():
    """Create .env file if it doesn't exist"""
    if not Path(".env").exists():
        colored_print("\nCreating .env file template...", Colors.BLUE)
        with open(".env", "w") as f:
            f.write("""# Required for core functionality
GROQ_API_KEY=your_groq_api_key_here

# Optional for better voice quality
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
""")
        colored_print("✅ Created .env file", Colors.GREEN)
        colored_print("\nIMPORTANT: Edit the .env file with your API keys before running the application.", Colors.WARNING)
    else:
        colored_print("✅ .env file already exists", Colors.GREEN)

def main():
    """Main setup function"""
    colored_print("\n=== AI Doctor VoiceBot Setup ===", Colors.HEADER)
    
    # Check Python version
    if not check_python_version():
        colored_print("\nPlease upgrade Python to version 3.8 or newer.", Colors.FAIL)
        return
    
    # Create virtual environment
    create_virtual_env()
    
    # Ask if user wants to install dependencies
    choice = input("\nDo you want to install Python dependencies now? (y/n): ").lower().strip()
    if choice in ('y', 'yes'):
        install_dependencies()
    
    # Check for FFmpeg
    check_ffmpeg()
    
    # Check for pyttsx3
    check_pyttsx3()
    
    # Create .env file
    create_env_file()
    
    colored_print("\n=== Setup Complete ===", Colors.HEADER)
    colored_print("\nTo run the application:", Colors.BOLD)
    colored_print("1. Activate the virtual environment (instructions above)", Colors.BLUE)
    colored_print("2. Run 'python voice_of_the_doctor.py'", Colors.BLUE)
    colored_print("\nNote: The application will run in text-only mode if all dependencies are not available.", Colors.WARNING)

if __name__ == "__main__":
    main() 