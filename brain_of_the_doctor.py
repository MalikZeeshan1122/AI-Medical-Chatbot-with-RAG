# AI DOCTOR 2.0
# (Vision and Voice)
#  Medical Chatbot with MultiModal LLM

import os
from dotenv import load_dotenv
import base64
from groq import Groq
import datetime
import platform
import sys
import time
import tempfile
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as ReportLabImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib import colors

# Voice-related imports
import speech_recognition as sr
from gtts import gTTS
from pydub import AudioSegment
from pydub.playback import play

# Load environment variables
load_dotenv()

# Set up colored text output for different platforms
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

def setup_api():
    """Setup and verify GROQ API key"""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise ValueError("Please set your GROQ_API_KEY in the .env file")
    return api_key

def encode_image(image_path):
    """Convert image to base64 format"""
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image file not found: {image_path}")
    
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def analyze_image_with_query(query, encoded_image):
    """Analyze image with GROQ API"""
    # Initialize client with API key
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
    
    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text", 
                    "text": query
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{encoded_image}",
                    },
                },
            ],
        }
    ]
    
    chat_completion = client.chat.completions.create(
        model="llama-3.2-90b-vision-preview",
        messages=messages,
        max_completion_tokens=1000
    )
    
    return chat_completion.choices[0].message.content

def text_to_speech(text, lang="en"):
    """Convert text to speech and play it"""
    try:
        colored_print("Converting text to speech...", Colors.WARNING)
        
        # Create a temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as fp:
            temp_filename = fp.name
        
        # Generate speech
        tts = gTTS(text=text, lang=lang, slow=False)
        tts.save(temp_filename)
        
        # Play the audio
        colored_print("Playing audio...", Colors.GREEN)
        sound = AudioSegment.from_mp3(temp_filename)
        play(sound)
        
        # Clean up the temporary file
        os.unlink(temp_filename)
        
        return True
    except Exception as e:
        colored_print(f"Error in text-to-speech: {str(e)}", Colors.FAIL)
        return False

def listen_for_voice_input():
    """Listen for voice input and convert to text"""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        colored_print("Please speak your question about the image...", Colors.WARNING)
        # Adjust for ambient noise
        recognizer.adjust_for_ambient_noise(source, duration=1)
        try:
            audio = recognizer.listen(source, timeout=10)
            colored_print("Processing your speech...", Colors.WARNING)
            
            # Convert speech to text
            text = recognizer.recognize_google(audio)
            colored_print(f"You said: {text}", Colors.GREEN)
            return text
        except sr.WaitTimeoutError:
            colored_print("No speech detected. Please try again.", Colors.FAIL)
            return None
        except sr.UnknownValueError:
            colored_print("Could not understand audio. Please try again.", Colors.FAIL)
            return None
        except sr.RequestError as e:
            colored_print(f"Could not request results; {e}", Colors.FAIL)
            return None
        except Exception as e:
            colored_print(f"Error: {str(e)}", Colors.FAIL)
            return None

def generate_pdf_report(result, image_path, query):
    """Generate a PDF report with the analysis result"""
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"medical_report_{timestamp}.pdf"
    
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    
    # Create custom styles
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=16,
        alignment=TA_CENTER,
        spaceAfter=20,
        textColor=colors.darkblue
    )
    
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.darkblue,
        spaceAfter=10
    )
    
    normal_style = ParagraphStyle(
        'BodyText',
        parent=styles['BodyText'],
        fontSize=12,
        alignment=TA_JUSTIFY,
        spaceBefore=6,
        spaceAfter=6
    )
    
    # Create the content elements
    elements = []
    
    # Add title
    elements.append(Paragraph("AI Doctor Medical Analysis Report", title_style))
    elements.append(Spacer(1, 10))
    
    # Add date and time
    date_str = datetime.datetime.now().strftime("%B %d, %Y at %H:%M")
    elements.append(Paragraph(f"Generated on: {date_str}", styles['Italic']))
    elements.append(Spacer(1, 20))
    
    # Add the query
    elements.append(Paragraph("Patient Query:", subtitle_style))
    elements.append(Paragraph(query, normal_style))
    elements.append(Spacer(1, 15))
    
    # Add the image
    try:
        img = ReportLabImage(image_path, width=300, height=200)
        elements.append(img)
        elements.append(Spacer(1, 15))
    except Exception as e:
        elements.append(Paragraph(f"(Image could not be included: {str(e)})", styles['Italic']))
        elements.append(Spacer(1, 15))
    
    # Add analysis results
    elements.append(Paragraph("Analysis Result:", subtitle_style))
    
    # Format the result by paragraphs
    paragraphs = result.split('\n\n')
    for para in paragraphs:
        if para.strip():
            elements.append(Paragraph(para, normal_style))
            elements.append(Spacer(1, 10))
    
    # Add disclaimer
    elements.append(Spacer(1, 20))
    disclaimer = "DISCLAIMER: This report is generated by an AI system and is not a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition."
    elements.append(Paragraph(disclaimer, styles['Italic']))
    
    # Build the PDF
    doc.build(elements)
    return filename

def print_fancy_header():
    """Print a fancy header for the application"""
    header = """
    █████╗ ██╗    ██████╗  ██████╗  ██████╗████████╗ ██████╗ ██████╗ 
    ██╔══██╗██║    ██╔══██╗██╔═══██╗██╔════╝╚══██╔══╝██╔═══██╗██╔══██╗
    ███████║██║    ██║  ██║██║   ██║██║        ██║   ██║   ██║██████╔╝
    ██╔══██║██║    ██║  ██║██║   ██║██║        ██║   ██║   ██║██╔══██╗
    ██║  ██║██████╗██████╔╝╚██████╔╝╚██████╗   ██║   ╚██████╔╝██║  ██║
    ╚═╝  ╚═╝╚═════╝╚═════╝  ╚═════╝  ╚═════╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝
                                                                      
    """
    colored_print(header, Colors.BLUE)
    colored_print("Welcome to AI Doctor 2.0 - Medical Image Analysis", Colors.GREEN)
    colored_print("=" * 60, Colors.BLUE)

def main():
    try:
        # Setup API key
        setup_api()
        
        # Print fancy header
        print_fancy_header()
        
        # Get image path from user
        colored_print("\nPlease provide the following information:", Colors.BOLD)
        image_path = input("Enter the path to your image file (e.g., acne.jpg): ")
        
        # Voice or text input option
        colored_print("\nHow would you like to input your question?", Colors.BOLD)
        colored_print("1. Type your question", Colors.BLUE)
        colored_print("2. Speak your question", Colors.BLUE)
        input_choice = input("Enter your choice (1 or 2): ")
        
        if input_choice == "2":
            query = listen_for_voice_input()
            if not query:
                colored_print("Falling back to text input...", Colors.WARNING)
                query = input("Enter your question about the image (e.g., 'Is there something wrong with my face?'): ")
        else:
            query = input("Enter your question about the image (e.g., 'Is there something wrong with my face?'): ")
        
        # Show processing message
        colored_print("\nProcessing your image... Please wait...", Colors.WARNING)
        
        # Process the image
        encoded_image = encode_image(image_path)
        
        # Analyze the image
        result = analyze_image_with_query(query, encoded_image)
        
        # Print the result with fancy formatting
        colored_print("\nANALYSIS RESULT:", Colors.HEADER + Colors.BOLD)
        colored_print("=" * 60, Colors.BLUE)
        print(result)
        colored_print("=" * 60, Colors.BLUE)
        
        # Ask if user wants to hear the result
        voice_output = input("\nWould you like me to read the result aloud? (yes/no): ").lower().strip()
        if voice_output in ('y', 'yes'):
            text_to_speech(result)
        
        # Ask if user wants a PDF report
        generate_pdf = input("\nWould you like to generate a PDF report? (yes/no): ").lower().strip()
        
        if generate_pdf in ('y', 'yes'):
            colored_print("Generating PDF report...", Colors.WARNING)
            pdf_file = generate_pdf_report(result, image_path, query)
            colored_print(f"PDF report generated successfully: {pdf_file}", Colors.GREEN)
        
        colored_print("\nThank you for using AI Doctor!", Colors.GREEN)
        
    except Exception as e:
        colored_print(f"Error: {str(e)}", Colors.FAIL)

if __name__ == "__main__":
    main()

