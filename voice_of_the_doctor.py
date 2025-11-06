# Voice of the Doctor
# Advanced speech-to-text and text-to-speech for medical conversations

import os
import sys
import time
import tempfile
import platform
import subprocess
import numpy as np
import wave
import json
from datetime import datetime
from dotenv import load_dotenv

# Audio recording and processing
import pyaudio
import soundfile as sf
from pydub import AudioSegment
from pydub.playback import play as pydub_play

# Speech recognition
import speech_recognition as sr

# Offline TTS
try:
    import pyttsx3
except ImportError:
    pass

# AI models
import groq
from groq import Groq
import elevenlabs
from elevenlabs.client import ElevenLabs

# Load environment variables
load_dotenv()

# Terminal colors for better UX
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

    @staticmethod
    def supports_color():
        """Check if the terminal supports color output"""
        plat = platform.system()
        supported_platform = plat != 'Windows' or 'ANSICON' in os.environ
        is_a_tty = hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()
        return supported_platform and is_a_tty

def colored_print(text, color_code):
    """Print text with color if supported"""
    if Colors.supports_color():
        print(f"{color_code}{text}{Colors.ENDC}")
    else:
        print(text)

# Step 1: Setup Audio recorder (ffmpeg & portaudio)
def check_audio_dependencies():
    """Check if required audio dependencies are installed"""
    dependencies = {
        "ffmpeg": {
            "installed": False,
            "required_for": "Audio processing"
        },
        "portaudio": {
            "installed": False,
            "required_for": "Audio recording"
        }
    }
    
    # Check for FFmpeg
    try:
        if platform.system() == 'Windows':
            # Windows: Try where command
            subprocess.run(['where', 'ffmpeg'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        else:
            # Unix: Try which command
            subprocess.run(['which', 'ffmpeg'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        dependencies["ffmpeg"]["installed"] = True
    except (subprocess.SubprocessError, FileNotFoundError):
        dependencies["ffmpeg"]["installed"] = False
    
    # Check for PortAudio (indirectly through PyAudio)
    try:
        p = pyaudio.PyAudio()
        p.terminate()
        dependencies["portaudio"]["installed"] = True
    except:
        dependencies["portaudio"]["installed"] = False
    
    return dependencies

class AudioRecorder:
    def __init__(self, rate=44100, chunk=1024, channels=1, format=pyaudio.paInt16):
        self.rate = rate
        self.chunk = chunk
        self.channels = channels
        self.format = format
        self.p = None
        self.stream = None
        self.frames = []
        
    def start_recording(self):
        """Start audio recording"""
        self.p = pyaudio.PyAudio()
        self.frames = []
        
        # Open audio stream
        self.stream = self.p.open(
            format=self.format,
            channels=self.channels,
            rate=self.rate,
            input=True,
            frames_per_buffer=self.chunk
        )
        
        colored_print("Recording started. Speak now...", Colors.GREEN)
        return self
        
    def add_audio(self, duration=None):
        """Record audio for a specified duration or until stopped"""
        if duration:
            frames_to_record = int(self.rate / self.chunk * duration)
            for i in range(frames_to_record):
                data = self.stream.read(self.chunk)
                self.frames.append(data)
                # Print a dot every second to show progress
                if i % int(self.rate / self.chunk) == 0:
                    print(".", end="", flush=True)
            print()
        else:
            # Record until manually stopped
            try:
                while True:
                    data = self.stream.read(self.chunk)
                    self.frames.append(data)
            except KeyboardInterrupt:
                pass
            
    def stop_recording(self):
        """Stop recording and close resources"""
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        
        if self.p:
            self.p.terminate()
            
        colored_print("Recording stopped.", Colors.GREEN)
        
    def save_recording(self, filename="recording.wav"):
        """Save recorded audio to a file"""
        # Make sure we have frames to save
        if not self.frames:
            colored_print("No audio recorded!", Colors.FAIL)
            return None
        
        # Save to WAV file
        wf = wave.open(filename, 'wb')
        wf.setnchannels(self.channels)
        wf.setsampwidth(self.p.get_sample_size(self.format))
        wf.setframerate(self.rate)
        wf.writeframes(b''.join(self.frames))
        wf.close()
        
        colored_print(f"Audio saved to {filename}", Colors.GREEN)
        return filename

# Step 2: Setup GROQ for text generation
def setup_groq():
    """Setup GROQ for text generation"""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key or api_key == "your_groq_api_key_here":
        colored_print("GROQ API key not found or not set. Please add it to your .env file:", Colors.FAIL)
        colored_print("GROQ_API_KEY=your_key_here", Colors.WARNING)
        return False
    
    return api_key

# Step 2.5: Setup Speech-to-Text using CloudSpeech (since GROQ doesn't have STT)
def transcribe_audio(audio_file):
    """Transcribe audio file using GROQ-based method"""
    if not os.path.exists(audio_file):
        colored_print(f"Audio file not found: {audio_file}", Colors.FAIL)
        return None
    
    try:
        # In a real implementation, we would need to use another service for STT since GROQ doesn't provide this
        # For now, let's simulate transcription with a descriptive message
        colored_print("Transcribing audio...", Colors.WARNING)
        colored_print("Note: GROQ doesn't provide direct speech-to-text. In a production environment, you would need to use:", Colors.WARNING)
        colored_print("1. Google Speech-to-Text", Colors.BLUE)
        colored_print("2. Azure Speech Services", Colors.BLUE)
        colored_print("3. AssemblyAI", Colors.BLUE)
        colored_print("4. Another STT service", Colors.BLUE)
        colored_print("\nFor this demo, proceed as if transcription succeeded.", Colors.BLUE)
        
        # For demonstration, let the user type the content of the audio
        colored_print("\nSince we can't directly transcribe with GROQ, please type what was said in the audio:", Colors.BOLD)
        transcript = input("> ")
        
        return transcript
    except Exception as e:
        colored_print(f"Error during transcription: {str(e)}", Colors.FAIL)
        return None

# Step 3: Setup Text-to-Speech model (elevenlabs)   
def setup_elevenlabs():
    """Setup ElevenLabs for high-quality text-to-speech"""
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        colored_print("ElevenLabs API key not found. Please add it to your .env file:", Colors.FAIL)
        colored_print("ELEVENLABS_API_KEY=your_key_here", Colors.WARNING)
        return False
    
    # Initialize the client
    client = ElevenLabs(api_key=api_key)
    elevenlabs.set_api_key(api_key)
    return True

def text_to_speech_elevenlabs(text, voice_name="Rachel", filename="response.mp3"):
    """Convert text to speech using ElevenLabs"""
    try:
        colored_print("Generating speech...", Colors.WARNING)
        
        # Create client
        client = elevenlabs.generate(
            text=text,
            voice=voice_name,
            model="eleven_multilingual_v2"
        )
        
        # Save to file
        with open(filename, "wb") as f:
            f.write(client)
            
        colored_print(f"Speech saved to {filename}", Colors.GREEN)
        return filename
    except Exception as e:
        colored_print(f"Error generating speech: {str(e)}", Colors.FAIL)
        return None

# New function for direct speech recognition
def recognize_speech_from_microphone():
    """Record and recognize speech directly using speech_recognition library"""
    colored_print("Initializing speech recognition...", Colors.WARNING)
    
    # Create a recognizer instance
    recognizer = sr.Recognizer()
    
    colored_print("Please speak your medical concerns clearly into the microphone...", Colors.BOLD)
    colored_print("(Press Ctrl+C to stop recording)", Colors.BLUE)
    
    try:
        # Use the default microphone as source
        with sr.Microphone() as source:
            # Adjust for ambient noise
            colored_print("Calibrating for background noise... Please wait...", Colors.WARNING)
            recognizer.adjust_for_ambient_noise(source, duration=1)
            
            colored_print("Listening... Speak now!", Colors.GREEN)
            
            # Listen for speech
            audio = recognizer.listen(source)
            
            colored_print("Processing speech...", Colors.WARNING)
            
            # Try to recognize the speech
            try:
                # Using Google's speech recognition (no API key needed for basic usage)
                transcript = recognizer.recognize_google(audio)
                
                colored_print("\nTranscription:", Colors.BOLD)
                colored_print("-" * 50, Colors.BLUE)
                print(transcript)
                colored_print("-" * 50, Colors.BLUE)
                
                return transcript
            except sr.UnknownValueError:
                colored_print("Could not understand the audio. Please try again.", Colors.FAIL)
            except sr.RequestError as e:
                colored_print(f"Error with the speech recognition service: {e}", Colors.FAIL)
    except KeyboardInterrupt:
        colored_print("\nSpeech recording stopped by user.", Colors.WARNING)
    except Exception as e:
        colored_print(f"Error during speech recognition: {str(e)}", Colors.FAIL)
    
    return None

# Step 4: Record audio
def record_patient_audio(duration=None):
    """Record audio from the patient"""
    # Check dependencies first
    dependencies = check_audio_dependencies()
    if not dependencies["portaudio"]["installed"]:
        colored_print("PortAudio is required for audio recording but not found.", Colors.FAIL)
        colored_print("Please install PortAudio as described in the README.md file.", Colors.WARNING)
        return None
    
    recorder = AudioRecorder()
    
    try:
        recorder.start_recording()
        
        if duration:
            colored_print(f"Recording for {duration} seconds...", Colors.WARNING)
            recorder.add_audio(duration)
        else:
            colored_print("Recording... Press Ctrl+C to stop when finished.", Colors.WARNING)
            recorder.add_audio()
    except KeyboardInterrupt:
        colored_print("\nRecording interrupted by user", Colors.WARNING)
    finally:
        recorder.stop_recording()
        
    # Save the recording with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"patient_recording_{timestamp}.wav"
    return recorder.save_recording(filename)

# Step 5: Transcribe audio
def process_patient_audio(audio_file):
    """Process recorded patient audio"""
    if not setup_groq():
        return None
    
    transcript = transcribe_audio(audio_file)
    
    if transcript:
        colored_print("\nTranscription:", Colors.BOLD)
        colored_print("-" * 50, Colors.BLUE)
        print(transcript)
        colored_print("-" * 50, Colors.BLUE)
        
    return transcript

# Step 6: Generate summary and medical analysis
def analyze_patient_transcript(transcript):
    """Generate medical analysis based on patient transcript using GROQ"""
    if not transcript:
        return None
    
    try:
        colored_print("Analyzing patient's speech with GROQ medical AI...", Colors.WARNING)
        
        api_key = setup_groq()
        if not api_key:
            return None
            
        client = Groq(api_key=api_key)
        
        response = client.chat.completions.create(
            model="llama3-70b-8192",  # Using llama3-70b from GROQ
            messages=[
                {"role": "system", "content": """You are an expert medical assistant with deep knowledge of clinical diagnostics. 
Analyze the patient's statement and provide a comprehensive assessment of:
1. Primary symptoms and concerns
2. Potential medical conditions that could explain the symptoms
3. Risk factors or warning signs
4. Priority level (low, medium, high)
5. Whether immediate medical attention may be needed

Be thorough, analytical, and focus on the medical aspects while maintaining a professional tone."""},
                {"role": "user", "content": f"Patient transcription: {transcript}\n\nPlease provide a detailed medical analysis."}
            ],
            temperature=0.3,
            max_tokens=800
        )
        
        analysis = response.choices[0].message.content
        
        colored_print("\nMedical Analysis:", Colors.BOLD)
        colored_print("-" * 50, Colors.BLUE)
        print(analysis)
        colored_print("-" * 50, Colors.BLUE)
        
        return analysis
    except Exception as e:
        colored_print(f"Error analyzing transcript: {str(e)}", Colors.FAIL)
        return None

# Step 7: Generate response
def generate_doctor_response(analysis):
    """Generate doctor's response based on the analysis using GROQ"""
    if not analysis:
        return None
    
    try:
        colored_print("Generating detailed doctor's response...", Colors.WARNING)
        
        api_key = setup_groq()
        if not api_key:
            return None
            
        client = Groq(api_key=api_key)
        
        response = client.chat.completions.create(
            model="llama3-70b-8192",  # Using llama3-70b from GROQ
            messages=[
                {"role": "system", "content": """You are a highly skilled, compassionate doctor speaking directly to a patient.
Based on the medical analysis provided, create a thorough yet understandable response that:
1. Acknowledges the patient's concerns with empathy
2. Explains potential diagnoses in layman's terms
3. Provides clear next steps and recommendations
4. Includes any urgent warning signs they should watch for
5. Offers lifestyle or home care advice when appropriate
6. Explains when they should seek further medical care

Strike a balance between being informative and reassuring, while being honest about any serious concerns.
Speak directly to the patient in a conversational, warm tone that builds trust."""},
                {"role": "user", "content": f"Medical analysis: {analysis}\n\nGenerate the doctor's verbal response to the patient:"}
            ],
            temperature=0.7,
            max_tokens=1000
        )
        
        doctor_response = response.choices[0].message.content
        
        colored_print("\nDoctor's Response:", Colors.BOLD)
        colored_print("-" * 50, Colors.BLUE)
        print(doctor_response)
        colored_print("-" * 50, Colors.BLUE)
        
        return doctor_response
    except Exception as e:
        colored_print(f"Error generating response: {str(e)}", Colors.FAIL)
        return None

# New function for offline text-to-speech
def speak_text_offline(text):
    """Speak text using offline TTS engine"""
    try:
        # Initialize the TTS engine
        engine = pyttsx3.init()
        
        # Get available voices
        voices = engine.getProperty('voices')
        
        # Try to set a female voice if available (for doctor's voice)
        for voice in voices:
            if platform.system() == 'Windows' and 'female' in voice.name.lower():
                engine.setProperty('voice', voice.id)
                break
            elif platform.system() == 'Darwin' and voice.id == 'com.apple.speech.synthesis.voice.samantha':
                engine.setProperty('voice', voice.id)
                break
            # For Linux
            elif platform.system() == 'Linux' and 'female' in voice.name.lower():
                engine.setProperty('voice', voice.id)
                break
        
        # Set properties
        engine.setProperty('rate', 150)  # Speed of speech
        engine.setProperty('volume', 0.9)  # Volume (0.0 to 1.0)
        
        # Speak the text
        colored_print("Speaking with offline TTS engine...", Colors.WARNING)
        engine.say(text)
        engine.runAndWait()
        return True
    except Exception as e:
        colored_print(f"Error with offline TTS: {str(e)}", Colors.FAIL)
        return False

# Step 8: Speak the response
def speak_doctor_response(response_text):
    """Convert the doctor's response to speech and play it"""
    if not response_text:
        return False
    
    # Try to use ElevenLabs first for better quality
    if setup_elevenlabs():
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"doctor_response_{timestamp}.mp3"
        
        try:
            colored_print("Generating ElevenLabs speech...", Colors.WARNING)
            audio_data = elevenlabs.generate(
                text=response_text,
                voice="Rachel",
                model="eleven_multilingual_v2"
            )
            
            # Save the audio
            colored_print(f"Saving speech to {filename}...", Colors.WARNING)
            with open(filename, "wb") as f:
                f.write(audio_data)
            
            # Play the audio
            colored_print("Playing doctor's response...", Colors.GREEN)
            pydub_play(AudioSegment.from_mp3(filename))
            return True
        except Exception as e:
            colored_print(f"ElevenLabs error: {str(e)}", Colors.WARNING)
            colored_print("Falling back to other speech methods...", Colors.WARNING)
    
    # Try pyttsx3 offline TTS as fallback
    try:
        if 'pyttsx3' in sys.modules:
            return speak_text_offline(response_text)
        else:
            colored_print("Offline TTS not available, falling back to gTTS...", Colors.WARNING)
    except Exception as e:
        colored_print(f"Error with offline TTS: {str(e)}", Colors.WARNING)
    
    # Fall back to gTTS if offline TTS fails or isn't available
    colored_print("Using gTTS text-to-speech...", Colors.WARNING)
    try:
        from gtts import gTTS
        
        # Create a temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as fp:
            temp_filename = fp.name
        
        # Generate speech
        tts = gTTS(text=response_text, lang="en", slow=False)
        tts.save(temp_filename)
        
        # Play the audio
        colored_print("Playing doctor's response...", Colors.GREEN)
        pydub_play(AudioSegment.from_mp3(temp_filename))
        
        # Clean up the temporary file
        os.unlink(temp_filename)
        
        return True
    except Exception as e:
        colored_print(f"Error in text-to-speech: {str(e)}", Colors.FAIL)
        return False

def print_fancy_header():
    """Print a fancy header for the application"""
    header = """
    ██╗   ██╗ ██████╗ ██╗ ██████╗███████╗     ██████╗ ███████╗    ████████╗██╗  ██╗███████╗
    ██║   ██║██╔═══██╗██║██╔════╝██╔════╝    ██╔═══██╗██╔════╝    ╚══██╔══╝██║  ██║██╔════╝
    ██║   ██║██║   ██║██║██║     █████╗      ██║   ██║█████╗         ██║   ███████║█████╗  
    ╚██╗ ██╔╝██║   ██║██║██║     ██╔══╝      ██║   ██║██╔══╝         ██║   ██╔══██║██╔══╝  
     ╚████╔╝ ╚██████╔╝██║╚██████╗███████╗    ╚██████╔╝██║            ██║   ██║  ██║███████╗
      ╚═══╝   ╚═════╝ ╚═╝ ╚═════╝╚══════╝     ╚═════╝ ╚═╝            ╚═╝   ╚═╝  ╚═╝╚══════╝
                                                                                            
    ██████╗  ██████╗  ██████╗████████╗ ██████╗ ██████╗                                      
    ██╔══██╗██╔═══██╗██╔════╝╚══██╔══╝██╔═══██╗██╔══██╗                                     
    ██║  ██║██║   ██║██║        ██║   ██║   ██║██████╔╝                                     
    ██║  ██║██║   ██║██║        ██║   ██║   ██║██╔══██╗                                     
    ██████╔╝╚██████╔╝╚██████╗   ██║   ╚██████╔╝██║  ██║                                     
    ╚═════╝  ╚═════╝  ╚═════╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝                                     
    """
    colored_print(header, Colors.BLUE)
    colored_print("Advanced Medical Voice Conversation System (GROQ Edition)", Colors.GREEN)
    colored_print("=" * 80, Colors.BLUE)

def main():
    """Main function to run the Voice of the Doctor application"""
    try:
        # Print fancy header
        print_fancy_header()
        
        # Check for API keys first
        colored_print("\nChecking API keys...", Colors.WARNING)
        groq_key = os.environ.get("GROQ_API_KEY")
        elevenlabs_key = os.environ.get("ELEVENLABS_API_KEY")
        
        if not groq_key or groq_key == "your_groq_api_key_here":
            colored_print("\n⚠️  GROQ API KEY NOT FOUND OR NOT SET", Colors.FAIL)
            colored_print("\nTo use this application, you need to:", Colors.WARNING)
            colored_print("1. Get a GROQ API key from: https://console.groq.com/", Colors.BLUE)
            colored_print("2. Add it to your .env file: GROQ_API_KEY=your_key_here", Colors.BLUE)
            colored_print("3. The API key is essential for text generation and medical analysis", Colors.BLUE)
            return
            
        if not elevenlabs_key or elevenlabs_key == "your_elevenlabs_api_key_here":
            colored_print("⚠️  ElevenLabs API key not found. Add it to your .env file for better voice quality.", Colors.WARNING)
            colored_print("   Will fall back to basic text-to-speech if needed.", Colors.WARNING)
            colored_print("   Get your ElevenLabs API key at: https://elevenlabs.io/", Colors.BLUE)
        else:
            colored_print("✅ ElevenLabs API key found", Colors.GREEN)
        
        # Check dependencies
        colored_print("\nChecking dependencies...", Colors.WARNING)
        dependencies = check_audio_dependencies()
        
        for dep, info in dependencies.items():
            status = "✅ Found" if info["installed"] else "❌ Not found"
            color = Colors.GREEN if info["installed"] else Colors.FAIL
            colored_print(f"{dep}: {status} ({info['required_for']})", color)
        
        missing_portaudio = not dependencies["portaudio"]["installed"]
        missing_ffmpeg = not dependencies["ffmpeg"]["installed"]
        
        if missing_portaudio and missing_ffmpeg:
            colored_print("\nBoth FFmpeg and PortAudio are missing. You can only use text-only mode (option 3).", Colors.WARNING)
            text_only = True
        elif missing_portaudio:
            colored_print("\nPortAudio is required for recording. Please install it as described in README.md", Colors.WARNING)
            colored_print("Windows: Download PyAudio from https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio", Colors.BLUE)
            colored_print("macOS: brew install portaudio", Colors.BLUE)
            colored_print("Linux: sudo apt-get install portaudio19-dev", Colors.BLUE)
            colored_print("\nYou can still use text-only mode (option 3).", Colors.GREEN)
            text_only = True
        elif missing_ffmpeg:
            colored_print("\nFFmpeg is required for audio playback. Please install it as described in README.md", Colors.WARNING)
            colored_print("Windows: Download from https://ffmpeg.org/download.html and add to PATH", Colors.BLUE)
            colored_print("macOS: brew install ffmpeg", Colors.BLUE)
            colored_print("Linux: sudo apt-get install ffmpeg", Colors.BLUE)
            colored_print("\nYou can still use text-only mode (option 3), but you won't be able to play audio responses.", Colors.GREEN)
            text_only = True
        else:
            colored_print("\n✅ All required components are available!", Colors.GREEN)
            text_only = False
            
        # Check if speech_recognition is available
        try:
            import speech_recognition as sr
            speech_recognition_available = True
            colored_print("✅ Speech recognition available", Colors.GREEN)
        except ImportError:
            speech_recognition_available = False
            colored_print("❌ Speech recognition not available (requires speech_recognition package)", Colors.WARNING)
            
        # Check for pyttsx3 for offline TTS
        try:
            import pyttsx3
            offline_tts_available = True
            colored_print("✅ Offline text-to-speech available (pyttsx3)", Colors.GREEN)
        except ImportError:
            offline_tts_available = False
            colored_print("❌ Offline text-to-speech not available (requires pyttsx3)", Colors.WARNING)
            colored_print("   Install with: pip install pyttsx3", Colors.BLUE)
        
        # Main application loop
        while True:
            colored_print("\nVoice of the Doctor - Ready", Colors.BOLD)
            
            if text_only:
                colored_print("1. Enter patient concerns as text", Colors.BLUE)
                colored_print("2. Exit", Colors.BLUE)
                
                choice = input("\nEnter your choice (1-2): ").strip()
                
                if choice == "1":
                    # Text input directly
                    colored_print("\nPlease enter the patient's concerns:", Colors.BOLD)
                    transcript = input("> ")
                    
                    if transcript:
                        analysis = analyze_patient_transcript(transcript)
                        
                        if analysis:
                            response = generate_doctor_response(analysis)
                            
                            if response and not missing_ffmpeg:
                                speak_choice = input("\nWould you like to hear the doctor's response? (y/n): ").lower().strip()
                                if speak_choice in ('y', 'yes'):
                                    speak_doctor_response(response)
                
                elif choice == "2":
                    # Exit the application
                    colored_print("\nThank you for using Voice of the Doctor!", Colors.GREEN)
                    break
                
                else:
                    colored_print("Invalid choice. Please enter 1 or 2.", Colors.FAIL)
            
            else:
                colored_print("1. Record patient audio", Colors.BLUE)
                colored_print("2. Process existing audio file", Colors.BLUE)
                colored_print("3. Skip audio and enter text directly", Colors.BLUE)
                if speech_recognition_available:
                    colored_print("4. Use direct speech recognition", Colors.BLUE)
                    colored_print("5. Exit", Colors.BLUE)
                    max_choice = 5
                else:
                    colored_print("4. Exit", Colors.BLUE)
                    max_choice = 4
                
                choice = input(f"\nEnter your choice (1-{max_choice}): ").strip()
                
                if choice == "1":
                    # Record new patient audio
                    colored_print("\nHow long would you like to record?", Colors.BOLD)
                    colored_print("1. 30 seconds", Colors.BLUE)
                    colored_print("2. 60 seconds", Colors.BLUE)
                    colored_print("3. Record until manually stopped (Ctrl+C)", Colors.BLUE)
                    
                    duration_choice = input("\nEnter your choice (1-3): ").strip()
                    
                    duration = None
                    if duration_choice == "1":
                        duration = 30
                    elif duration_choice == "2":
                        duration = 60
                    
                    audio_file = record_patient_audio(duration)
                    
                    if audio_file:
                        # Process the recording
                        transcript = process_patient_audio(audio_file)
                        
                        if transcript:
                            analysis = analyze_patient_transcript(transcript)
                            
                            if analysis:
                                response = generate_doctor_response(analysis)
                                
                                if response:
                                    speak_choice = input("\nWould you like to hear the doctor's response? (y/n): ").lower().strip()
                                    if speak_choice in ('y', 'yes'):
                                        speak_doctor_response(response)
                
                elif choice == "2":
                    # Process existing audio file
                    audio_file = input("\nEnter the path to the audio file: ").strip()
                    
                    if not os.path.exists(audio_file):
                        colored_print(f"File not found: {audio_file}", Colors.FAIL)
                        continue
                    
                    transcript = process_patient_audio(audio_file)
                    
                    if transcript:
                        analysis = analyze_patient_transcript(transcript)
                        
                        if analysis:
                            response = generate_doctor_response(analysis)
                            
                            if response:
                                speak_choice = input("\nWould you like to hear the doctor's response? (y/n): ").lower().strip()
                                if speak_choice in ('y', 'yes'):
                                    speak_doctor_response(response)
                
                elif choice == "3":
                    # Skip audio and enter text directly
                    colored_print("\nPlease enter the patient's concerns:", Colors.BOLD)
                    transcript = input("> ")
                    
                    if transcript:
                        analysis = analyze_patient_transcript(transcript)
                        
                        if analysis:
                            response = generate_doctor_response(analysis)
                            
                            if response:
                                speak_choice = input("\nWould you like to hear the doctor's response? (y/n): ").lower().strip()
                                if speak_choice in ('y', 'yes'):
                                    speak_doctor_response(response)
                
                elif choice == "4" and speech_recognition_available:
                    # Use direct speech recognition
                    transcript = recognize_speech_from_microphone()
                    
                    if transcript:
                        analysis = analyze_patient_transcript(transcript)
                        
                        if analysis:
                            response = generate_doctor_response(analysis)
                            
                            if response:
                                speak_choice = input("\nWould you like to hear the doctor's response? (y/n): ").lower().strip()
                                if speak_choice in ('y', 'yes'):
                                    speak_doctor_response(response)
                
                elif (choice == "4" and not speech_recognition_available) or (choice == "5" and speech_recognition_available):
                    # Exit the application
                    colored_print("\nThank you for using Voice of the Doctor!", Colors.GREEN)
                    break
                
                else:
                    colored_print(f"Invalid choice. Please enter 1-{max_choice}.", Colors.FAIL)
    
    except KeyboardInterrupt:
        colored_print("\nApplication terminated by user.", Colors.WARNING)
    except Exception as e:
        colored_print(f"Error: {str(e)}", Colors.FAIL)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()


