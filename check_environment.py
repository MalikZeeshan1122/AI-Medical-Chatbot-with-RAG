#!/usr/bin/env python
"""
AI Doctor VoiceBot - Environment Checker
This script checks your environment to see what features of AI Doctor VoiceBot will work.
"""

import os
import sys
import subprocess
import platform
import importlib.util
from pathlib import Path
from collections import OrderedDict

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
        return False, f"Python {version.major}.{version.minor}"
    return True, f"Python {version.major}.{version.minor}"

def check_package(package_name):
    """Check if a Python package is installed"""
    spec = importlib.util.find_spec(package_name)
    return spec is not None

def check_api_keys():
    """Check if API keys are set in environment"""
    from dotenv import load_dotenv
    load_dotenv()
    
    keys = {
        "GROQ_API_KEY": os.environ.get("GROQ_API_KEY"),
        "ELEVENLABS_API_KEY": os.environ.get("ELEVENLABS_API_KEY")
    }
    
    return {
        name: (value is not None and value != f"your_{name.lower()}_here") 
        for name, value in keys.items()
    }

def check_ffmpeg():
    """Check if FFmpeg is installed"""
    try:
        if platform.system() == 'Windows':
            subprocess.run(['where', 'ffmpeg'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        else:
            subprocess.run(['which', 'ffmpeg'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return True
    except (subprocess.SubprocessError, FileNotFoundError):
        return False

def check_portaudio():
    """Check if PortAudio is installed (via PyAudio)"""
    if not check_package("pyaudio"):
        return False
    
    try:
        import pyaudio
        p = pyaudio.PyAudio()
        p.terminate()
        return True
    except:
        return False

def check_environment():
    """Check the environment and return status"""
    results = OrderedDict()
    
    # Check Python version
    python_ok, python_version = check_python_version()
    results["Python 3.8+"] = {
        "status": python_ok,
        "message": python_version,
        "critical": True
    }
    
    # Check required packages
    required_packages = [
        ("groq", "GROQ API client", True),
        ("python-dotenv", "Environment variables", True),
        ("reportlab", "PDF generation", False),
        ("elevenlabs", "High-quality TTS", False),
        ("numpy", "Data processing", False),
        ("pyaudio", "Voice recording", False),
        ("pydub", "Audio processing", False),
        ("soundfile", "Audio file handling", False),
        ("ffmpeg", "Audio conversion", False),
        ("gtts", "Basic TTS", False)
    ]
    
    for package, desc, critical in required_packages:
        package_name = package.replace("-", "_")
        results[f"{package} ({desc})"] = {
            "status": check_package(package_name),
            "message": "Installed" if check_package(package_name) else "Not installed",
            "critical": critical
        }
    
    # Check system dependencies
    results["FFmpeg"] = {
        "status": check_ffmpeg(),
        "message": "Installed" if check_ffmpeg() else "Not installed",
        "critical": False
    }
    
    results["PortAudio"] = {
        "status": check_portaudio(),
        "message": "Installed" if check_portaudio() else "Not installed",
        "critical": False
    }
    
    # Check API keys
    api_keys = check_api_keys()
    for key, status in api_keys.items():
        results[key] = {
            "status": status,
            "message": "Set" if status else "Not set",
            "critical": key == "GROQ_API_KEY"
        }
    
    return results

def print_feature_availability(results):
    """Print what features will be available based on the environment check"""
    missing_critical = any(info["critical"] and not info["status"] for info in results.values())
    if missing_critical:
        colored_print("\n❌ Critical components are missing. The application may not run correctly.", Colors.FAIL)
    
    has_ffmpeg = results["FFmpeg"]["status"]
    has_portaudio = results["PortAudio"]["status"]
    has_groq = results["GROQ_API_KEY"]["status"]
    has_elevenlabs = results["ELEVENLABS_API_KEY"]["status"]
    
    colored_print("\n=== Available Features ===", Colors.HEADER)
    
    if not has_groq:
        colored_print("❌ GROQ API key is required for the application to function.", Colors.FAIL)
        return
    
    colored_print("✅ Text-based medical analysis", Colors.GREEN)
    
    if has_ffmpeg and has_portaudio:
        colored_print("✅ Full voice recording and playback", Colors.GREEN)
    elif has_ffmpeg:
        colored_print("✅ Text input with voice playback", Colors.GREEN)
        colored_print("❌ Voice recording (requires PortAudio)", Colors.WARNING)
    elif has_portaudio:
        colored_print("✅ Voice recording with text output", Colors.GREEN)
        colored_print("❌ Voice playback (requires FFmpeg)", Colors.WARNING)
    else:
        colored_print("❌ Voice features not available (requires FFmpeg and PortAudio)", Colors.WARNING)
        colored_print("   Will run in text-only mode", Colors.BLUE)
    
    if has_elevenlabs:
        colored_print("✅ High-quality text-to-speech with ElevenLabs", Colors.GREEN)
    else:
        colored_print("❌ Using basic text-to-speech (ElevenLabs API key not found)", Colors.WARNING)

def main():
    """Main function to check environment"""
    colored_print("\n=== AI Doctor VoiceBot - Environment Check ===", Colors.HEADER)
    
    try:
        import python_dotenv
    except ImportError:
        colored_print("\nWARNING: python-dotenv not installed. Install it first:", Colors.WARNING)
        colored_print("pip install python-dotenv", Colors.BLUE)
        return
    
    results = check_environment()
    
    colored_print("\nEnvironment Status:", Colors.BOLD)
    for name, info in results.items():
        status_icon = "✅" if info["status"] else "❌"
        status_color = Colors.GREEN if info["status"] else (Colors.FAIL if info["critical"] else Colors.WARNING)
        colored_print(f"{status_icon} {name}: {info['message']}", status_color)
    
    print_feature_availability(results)
    
    if any(not info["status"] and info["critical"] for name, info in results.items()):
        colored_print("\nSome critical components are missing. Run setup.py to fix:", Colors.WARNING)
        colored_print("python setup.py", Colors.BLUE)
    else:
        colored_print("\nYou can run the application with:", Colors.BOLD)
        colored_print("python voice_of_the_doctor.py", Colors.BLUE)

if __name__ == "__main__":
    main() 