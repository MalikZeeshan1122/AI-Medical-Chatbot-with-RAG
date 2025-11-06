#!/usr/bin/env python3
"""
AI Doctor VoiceBot - Streamlit App
A web interface for the AI Doctor VoiceBot for medical consultation.
"""

import os
import time
import glob
from datetime import datetime, timedelta
from dotenv import load_dotenv
import streamlit as st
import groq
import json
import pyttsx3
import speech_recognition as sr
from gtts import gTTS
import tempfile
import base64
import sounddevice as sd
import soundfile as sf
import numpy as np
import wave
from PIL import Image
import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as ReportLabImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import openpyxl

# Load environment variables
load_dotenv()

# Set page configuration
st.set_page_config(
    page_title="MediBot AI Assistant",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Doctor profiles
DOCTOR_PROFILES = {
    "General Physician": {
        "name": "Dr. Sarah Johnson",
        "qualification": "MBBS, MD (Internal Medicine)",
        "experience": "15 years",
        "specialization": "General Medicine, Preventive Care",
        "bio": "Experienced general physician with expertise in comprehensive patient care and preventive medicine.",
        "availability": "Mon-Fri, 9 AM - 5 PM",
        "languages": ["English", "Spanish"],
        "rating": 4.8,
        "patients_seen": 5000,
        "research_papers": 12,
        "awards": ["Best Doctor 2022", "Excellence in Patient Care 2021"]
    },
    "Cardiologist": {
        "name": "Dr. Michael Chen",
        "qualification": "MBBS, MD (Cardiology), DM (Cardiology)",
        "experience": "20 years",
        "specialization": "Cardiovascular Diseases, Heart Health",
        "bio": "Renowned cardiologist specializing in heart health and cardiovascular diseases.",
        "availability": "Mon-Sat, 10 AM - 6 PM",
        "languages": ["English", "Mandarin"],
        "rating": 4.9,
        "patients_seen": 8000,
        "research_papers": 25,
        "awards": ["Cardiologist of the Year 2023", "Research Excellence Award 2022"]
    },
    "Pediatrician": {
        "name": "Dr. Emily Rodriguez",
        "qualification": "MBBS, MD (Pediatrics)",
        "experience": "12 years",
        "specialization": "Child Health, Growth & Development",
        "bio": "Dedicated pediatrician with expertise in child health and development.",
        "availability": "Mon-Fri, 8 AM - 4 PM",
        "languages": ["English", "Spanish", "French"],
        "rating": 4.7,
        "patients_seen": 6000,
        "research_papers": 8,
        "awards": ["Pediatrician of the Year 2022", "Community Service Award 2021"]
    },
    "Neurologist": {
        "name": "Dr. James Wilson",
        "qualification": "MBBS, MD (Neurology), DM (Neurology)",
        "experience": "18 years",
        "specialization": "Brain & Nervous System Disorders",
        "bio": "Expert neurologist specializing in brain and nervous system disorders.",
        "availability": "Mon-Thu, 9 AM - 5 PM",
        "languages": ["English", "German"],
        "rating": 4.9,
        "patients_seen": 7000,
        "research_papers": 30,
        "awards": ["Neurologist of the Year 2023", "Research Innovation Award 2022"]
    },
    "Psychiatrist": {
        "name": "Dr. Lisa Patel",
        "qualification": "MBBS, MD (Psychiatry)",
        "experience": "14 years",
        "specialization": "Mental Health, Behavioral Disorders",
        "bio": "Compassionate psychiatrist specializing in mental health and behavioral disorders.",
        "availability": "Mon-Fri, 10 AM - 6 PM",
        "languages": ["English", "Hindi", "Gujarati"],
        "rating": 4.8,
        "patients_seen": 4500,
        "research_papers": 15,
        "awards": ["Mental Health Excellence Award 2023", "Patient Care Award 2022"]
    },
    "Dermatologist": {
        "name": "Dr. David Kim",
        "qualification": "MBBS, MD (Dermatology)",
        "experience": "16 years",
        "specialization": "Skin Conditions, Cosmetic Procedures",
        "bio": "Expert dermatologist with extensive experience in treating skin conditions.",
        "availability": "Mon-Sat, 9 AM - 5 PM",
        "languages": ["English", "Korean", "Japanese"],
        "rating": 4.7,
        "patients_seen": 5500,
        "research_papers": 18,
        "awards": ["Dermatologist of the Year 2023", "Clinical Excellence Award 2022"]
    }
}

# AI Model Configuration
AI_MODELS = {
    "Basic": {
        "model": "llama3-70b-8192",
        "temperature": 0.3,
        "max_tokens": 800,
        "description": "Standard medical analysis model"
    },
    "Advanced": {
        "model": "llama3-70b-8192",
        "temperature": 0.5,
        "max_tokens": 1200,
        "description": "Enhanced analysis with more detailed responses"
    },
    "Expert": {
        "model": "llama3-70b-8192",
        "temperature": 0.7,
        "max_tokens": 1500,
        "description": "Comprehensive analysis with extensive medical knowledge"
    }
}

# Voice Configuration
VOICE_PROFILES = {
    "Dr. Sarah Johnson": {
        "voice_id": "EXAVITQu4vr4xnSDxMaL",  # Rachel voice
        "stability": 0.5,
        "similarity_boost": 0.75
    },
    "Dr. Michael Chen": {
        "voice_id": "pNInz6obpgDQGcFmaJgB",  # Adam voice
        "stability": 0.5,
        "similarity_boost": 0.75
    },
    "Dr. Emily Rodriguez": {
        "voice_id": "EXAVITQu4vr4xnSDxMaL",  # Rachel voice
        "stability": 0.5,
        "similarity_boost": 0.75
    },
    "Dr. James Wilson": {
        "voice_id": "pNInz6obpgDQGcFmaJgB",  # Adam voice
        "stability": 0.5,
        "similarity_boost": 0.75
    },
    "Dr. Lisa Patel": {
        "voice_id": "EXAVITQu4vr4xnSDxMaL",  # Rachel voice
        "stability": 0.5,
        "similarity_boost": 0.75
    },
    "Dr. David Kim": {
        "voice_id": "pNInz6obpgDQGcFmaJgB",  # Adam voice
        "stability": 0.5,
        "similarity_boost": 0.75
    }
}

# Patient Voice Configuration
PATIENT_VOICE = {
    "Male Patient": {
        "voice_id": "pNInz6obpgDQGcFmaJgB",  # Adam voice
        "stability": 0.5,
        "similarity_boost": 0.75
    },
    "Female Patient": {
        "voice_id": "EXAVITQu4vr4xnSDxMaL",  # Rachel voice
        "stability": 0.5,
        "similarity_boost": 0.75
    }
}

# Add new constants after DOCTOR_PROFILES
VITAL_SIGNS = {
    "Blood Pressure": {"unit": "mmHg", "normal_range": "90/60-140/90"},
    "Heart Rate": {"unit": "bpm", "normal_range": "60-100"},
    "Temperature": {"unit": "°F", "normal_range": "97.8-99.0"},
    "Oxygen Saturation": {"unit": "%", "normal_range": "95-100"},
    "Respiratory Rate": {"unit": "breaths/min", "normal_range": "12-20"}
}

MEDICATION_CATEGORIES = [
    "Prescription Medications",
    "Over-the-Counter Medications",
    "Supplements",
    "Herbal Remedies"
]

# Add new voice customization constants after VOICE_PROFILES
VOICE_CUSTOMIZATION = {
    "Speed": {
        "min": 0.5,
        "max": 2.0,
        "default": 1.0,
        "step": 0.1,
        "description": "Adjust the speaking speed"
    },
    "Pitch": {
        "min": 0.5,
        "max": 2.0,
        "default": 1.0,
        "step": 0.1,
        "description": "Adjust the voice pitch"
    },
    "Volume": {
        "min": 0.0,
        "max": 1.0,
        "default": 1.0,
        "step": 0.1,
        "description": "Adjust the voice volume"
    },
    "Emphasis": {
        "min": 0.0,
        "max": 1.0,
        "default": 0.5,
        "step": 0.1,
        "description": "Adjust the emphasis on important words"
    }
}

# Apply custom CSS
st.markdown("""
<style>
    .main {
        padding: 2rem;
    }
    .stTextArea textarea {
        height: 150px;
    }
    .stButton button {
        background-color: #4e73df;
        color: white;
        border-radius: 5px;
        padding: 0.5rem 1rem;
        font-weight: bold;
    }
    .stButton button:hover {
        background-color: #2e59d9;
    }
    .analysis-container {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 5px;
        margin-bottom: 1rem;
    }
    .response-container {
        background-color: #e8f4f8;
        padding: 1rem;
        border-radius: 5px;
    }
    .disclaimer {
        font-size: 0.8rem;
        color: #6c757d;
        margin-top: 2rem;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
    .consultation-item {
        padding: 0.5rem;
        margin: 0.5rem 0;
        border-radius: 5px;
        background-color: white;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    .consultation-item:hover {
        background-color: #e9ecef;
    }
    .doctor-profile {
        background-color: white;
        padding: 1rem;
        border-radius: 5px;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    .chat-container {
        height: 400px;
        overflow-y: auto;
        padding: 1rem;
        background-color: #f8f9fa;
        border-radius: 5px;
        margin-bottom: 1rem;
    }
    .chat-message {
        margin-bottom: 1rem;
        padding: 0.5rem;
        border-radius: 5px;
    }
    .user-message {
        background-color: #e3f2fd;
        margin-left: 20%;
    }
    .doctor-message {
        background-color: #f5f5f5;
        margin-right: 20%;
    }
</style>
""", unsafe_allow_html=True)

def text_to_speech(text, language='en'):
    """Convert text to speech using gTTS"""
    try:
        tts = gTTS(text=text, lang=language)
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as fp:
            tts.save(fp.name)
            return fp.name
    except Exception as e:
        st.error(f"Error in text-to-speech: {str(e)}")
        return None

def speech_to_text(audio_file):
    """Convert speech to text using SpeechRecognition"""
    try:
        recognizer = sr.Recognizer()
        with sr.AudioFile(audio_file) as source:
            # Adjust for ambient noise
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            # Record audio
            audio = recognizer.record(source)
            # Try different recognition services
            try:
                text = recognizer.recognize_google(audio)
                return text
            except sr.UnknownValueError:
                st.error("Could not understand audio. Please speak clearly and try again.")
                return None
            except sr.RequestError as e:
                st.error(f"Could not request results; {str(e)}")
                return None
    except Exception as e:
        st.error(f"Error in speech-to-text: {str(e)}")
        return None

def load_consultation_history():
    """Load consultation history from saved files"""
    consultations = []
    for file in glob.glob("consultation_*.txt"):
        with open(file, "r") as f:
            content = f.read()
            # Extract date and patient information
            lines = content.split("\n")
            date = lines[1].split(": ")[1]
            
            # Extract patient information
            patient_info = {}
            for line in lines:
                if "PATIENT INFORMATION:" in line:
                    start_idx = lines.index(line) + 2
                    while start_idx < len(lines) and lines[start_idx].strip() and not lines[start_idx].startswith("-"):
                        if ":" in lines[start_idx]:
                            key, value = lines[start_idx].split(":", 1)
                            patient_info[key.strip()] = value.strip()
                        start_idx += 1
                    break
            
            # Extract description
            description = ""
            for line in lines:
                if "PATIENT DESCRIPTION:" in line:
                    start_idx = lines.index(line) + 2
                    while start_idx < len(lines) and lines[start_idx].strip() and not lines[start_idx].startswith("-"):
                        description += lines[start_idx] + " "
                        start_idx += 1
                    break
            
            consultations.append({
                "file": file,
                "date": date,
                "patient_info": patient_info,
                "description": description.strip()
            })
    return sorted(consultations, key=lambda x: x["date"], reverse=True)

def load_consultation(file_path):
    """Load a specific consultation file"""
    with open(file_path, "r") as f:
        return f.read()

def check_api_key():
    """Check if GROQ API key is set"""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        st.error("Error: GROQ API key not found!")
        st.info("""
        Please set your GROQ API key in a .env file like this:
        ```
        GROQ_API_KEY=your_key_here
        ```
        Get your API key from: https://console.groq.com/
        """)
        return False
    return api_key

def record_audio(duration=5, sample_rate=44100):
    """Record audio from microphone"""
    try:
        # Record audio
        recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1)
        sd.wait()  # Wait until recording is finished
        return recording, sample_rate
    except Exception as e:
        st.error(f"Error recording audio: {str(e)}")
        return None, None

def save_audio(recording, sample_rate, filename):
    """Save recorded audio to file"""
    try:
        # Ensure the recording is in the correct format
        if recording is not None and len(recording) > 0:
            # Normalize audio
            recording = recording / np.max(np.abs(recording))
            # Save as WAV file
            sf.write(filename, recording, sample_rate)
            return filename
        else:
            st.error("No audio data recorded")
            return None
    except Exception as e:
        st.error(f"Error saving audio: {str(e)}")
        return None

def text_to_speech_advanced(text, doctor_profile, language='en'):
    """Convert text to speech using gTTS with advanced customization"""
    try:
        # Get voice customization settings from session state
        voice_settings = st.session_state.get('voice_settings', {
            'speed': 1.0,
            'pitch': 1.0,
            'volume': 1.0,
            'emphasis': 0.5
        })
        
        # Create a temporary file with a unique name
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        temp_filename = f"temp_audio_{timestamp}.mp3"
        
        # Generate speech with customized settings
        tts = gTTS(text=text, lang=language, slow=False)
        
        # Apply voice customization
        if hasattr(tts, 'speed'):
            tts.speed = voice_settings['speed']
        if hasattr(tts, 'pitch'):
            tts.pitch = voice_settings['pitch']
        if hasattr(tts, 'volume'):
            tts.volume = voice_settings['volume']
        
        tts.save(temp_filename)
        return temp_filename
    except Exception as e:
        st.error(f"Error in text-to-speech: {str(e)}")
        return None

def analyze_symptoms(transcript, doctor_profile, model_config):
    """Analyze patient symptoms using GROQ AI with advanced configuration"""
    with st.spinner("Analyzing your symptoms..."):
        api_key = check_api_key()
        if not api_key:
            return None
        
        try:
            client = groq.Groq(api_key=api_key)
            
            system_prompt = f"""You are {doctor_profile['name']}, a {doctor_profile['qualification']} with {doctor_profile['experience']} of experience.
Specializing in {doctor_profile['specialization']}, you provide expert medical analysis and advice.

Analyze the patient's statement and provide a comprehensive assessment of:
1. Primary symptoms and concerns
2. Potential medical conditions that could explain the symptoms
3. Risk factors or warning signs
4. Priority level (low, medium, high)
5. Whether immediate medical attention may be needed
6. Recommended diagnostic tests
7. Treatment options
8. Follow-up recommendations

Be thorough, analytical, and focus on the medical aspects while maintaining a professional tone.
Use medical terminology appropriately but explain complex terms in layman's language."""
            
            response = client.chat.completions.create(
                model=model_config["model"],
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Patient description: {transcript}\n\nPlease provide a detailed medical analysis."}
                ],
                temperature=model_config["temperature"],
                max_tokens=model_config["max_tokens"]
            )
            
            return response.choices[0].message.content
        except Exception as e:
            st.error(f"Error: {str(e)}")
            return None

def generate_doctor_response(analysis, doctor_profile, temperature=0.7, max_tokens=1000):
    """Generate a doctor's response based on the analysis"""
    with st.spinner("Generating doctor's response..."):
        api_key = check_api_key()
        if not api_key:
            return None
        
        try:
            # Initialize the GROQ client
            client = groq.Groq(api_key=api_key)
            
            # Create the response prompt with doctor profile
            system_prompt = f"""You are {doctor_profile['name']}, a {doctor_profile['qualification']} with {doctor_profile['experience']} of experience.
Specializing in {doctor_profile['specialization']}, you provide expert medical advice with compassion and clarity.

Based on the medical analysis provided, create a thorough yet understandable response that:
1. Acknowledges the patient's concerns with empathy
2. Explains potential diagnoses in layman's terms
3. Provides clear next steps and recommendations
4. Includes any urgent warning signs they should watch for
5. Offers lifestyle or home care advice when appropriate
6. Explains when they should seek further medical care

Strike a balance between being informative and reassuring, while being honest about any serious concerns.
Speak directly to the patient in a conversational, warm tone that builds trust."""
            
            response = client.chat.completions.create(
                model="llama3-70b-8192",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Medical analysis: {analysis}\n\nGenerate the doctor's verbal response to the patient:"}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return response.choices[0].message.content
        except Exception as e:
            st.error(f"Error: {str(e)}")
            return None

def save_consultation(consultation_data):
    """Save consultation data to both text and Excel files"""
    try:
        # Get patient information from session state
        patient_info = {
            'Patient Name': st.session_state.get('patient_name', 'N/A'),
            'Age': st.session_state.get('patient_age', 'N/A'),
            'Gender': st.session_state.get('patient_gender', 'N/A'),
            'Phone': st.session_state.get('patient_phone', 'N/A'),
            'Email': st.session_state.get('patient_email', 'N/A'),
            'Address': st.session_state.get('patient_address', 'N/A'),
            'Blood Group': st.session_state.get('patient_blood_group', 'N/A'),
            'Emergency Contact': st.session_state.get('patient_emergency_contact', 'N/A')
        }
        
        # Add patient information to consultation data
        consultation_data.update(patient_info)
        
        # Save to text file
        with open(CONSULTATION_HISTORY_FILE, 'a', encoding='utf-8') as f:
            f.write("\n" + "="*50 + "\n")
            for key, value in consultation_data.items():
                f.write(f"{key}: {value}\n")
            f.write("="*50 + "\n")
        
        # Save to Excel file
        try:
            if os.path.exists(CONSULTATION_HISTORY_EXCEL):
                df = pd.read_excel(CONSULTATION_HISTORY_EXCEL)
            else:
                df = pd.DataFrame()
            
            # Add new consultation data
            new_row = pd.DataFrame([consultation_data])
            df = pd.concat([df, new_row], ignore_index=True)
            
            # Save to Excel with formatting
            with pd.ExcelWriter(CONSULTATION_HISTORY_EXCEL, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Consultations')
                worksheet = writer.sheets['Consultations']
                
                # Format column widths
                for idx, col in enumerate(df.columns):
                    max_length = max(
                        df[col].astype(str).apply(len).max(),
                        len(str(col))
                    )
                    worksheet.column_dimensions[chr(65 + idx)].width = max_length + 2
                
                # Format header
                for cell in worksheet[1]:
                    cell.font = openpyxl.styles.Font(bold=True)
                    cell.fill = openpyxl.styles.PatternFill(start_color='CCCCCC', end_color='CCCCCC', fill_type='solid')
                    cell.alignment = openpyxl.styles.Alignment(horizontal='center')
                
                # Format data cells
                for row in worksheet.iter_rows(min_row=2):
                    for cell in row:
                        cell.alignment = openpyxl.styles.Alignment(horizontal='center', vertical='center', wrap_text=True)
        except Exception as e:
            st.error(f"Error saving to Excel: {str(e)}")
            
    except Exception as e:
        st.error(f"Error saving consultation: {str(e)}")

def analyze_image_with_query(query, encoded_image):
    """Analyze image with GROQ API"""
    try:
        client = groq.Groq(api_key=os.environ.get("GROQ_API_KEY"))
        
        # Combine the instructions with the user's query
        enhanced_query = f"""Please analyze this medical image and provide a detailed, structured report that includes:

1. Visual Description:
   - Detailed observation of visible features
   - Location and characteristics of any abnormalities
   - Color, texture, and other relevant physical attributes

2. Medical Assessment:
   - Potential medical conditions or concerns
   - Severity level (mild, moderate, severe)
   - Risk factors or warning signs

3. Recommendations:
   - Suggested next steps
   - When to seek medical attention
   - Preventive measures if applicable

4. Follow-up:
   - Recommended follow-up timeline
   - What to monitor
   - When to seek emergency care

User's specific question: {query}

Please provide a thorough analysis using medical terminology appropriately but explain complex terms in layman's language."""
        
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text", 
                        "text": enhanced_query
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
            max_completion_tokens=1500
        )
        
        return chat_completion.choices[0].message.content
    except Exception as e:
        st.error(f"Error analyzing image: {str(e)}")
        return None

def generate_pdf_report(result, image_path, query, doctor_profile):
    """Generate a PDF report with the analysis result"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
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
    
    # Add date and doctor info
    date_str = datetime.now().strftime("%B %d, %Y at %H:%M")
    elements.append(Paragraph(f"Generated on: {date_str}", styles['Italic']))
    elements.append(Paragraph(f"Doctor: {doctor_profile['name']} ({doctor_profile['qualification']})", styles['Italic']))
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

def save_vital_signs(vital_signs_data):
    """Save vital signs data to a CSV file"""
    try:
        df = pd.DataFrame(vital_signs_data)
        df.to_csv('vital_signs_history.csv', index=False)
        return True
    except Exception as e:
        st.error(f"Error saving vital signs: {str(e)}")
        return False

def load_vital_signs():
    """Load vital signs history from CSV file"""
    try:
        if os.path.exists('vital_signs_history.csv'):
            return pd.read_csv('vital_signs_history.csv')
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Error loading vital signs: {str(e)}")
        return pd.DataFrame()

def plot_vital_signs_history(df, vital_sign):
    """Create a line plot for vital signs history"""
    try:
        fig = px.line(df, x='Date', y=vital_sign,
                     title=f'{vital_sign} History',
                     labels={'Date': 'Date', vital_sign: f'{vital_sign} ({VITAL_SIGNS[vital_sign]["unit"]})'})
        return fig
    except Exception as e:
        st.error(f"Error creating plot: {str(e)}")
        return None

def save_medication_history(medication_data):
    """Save medication history to a CSV file"""
    try:
        df = pd.DataFrame(medication_data)
        df.to_csv('medication_history.csv', index=False)
        return True
    except Exception as e:
        st.error(f"Error saving medication history: {str(e)}")
        return False

def load_medication_history():
    """Load medication history from CSV file"""
    try:
        if os.path.exists('medication_history.csv'):
            return pd.read_csv('medication_history.csv')
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Error loading medication history: {str(e)}")
        return pd.DataFrame()

def main():
    # Sidebar
    with st.sidebar:
        st.title("👨‍⚕️ Doctor Selection")
        
        # Doctor search
        search_query = st.text_input("🔍 Search Doctor by Name", "")
        
        # Filter doctors based on search query
        filtered_doctors = {
            specialty: profile for specialty, profile in DOCTOR_PROFILES.items()
            if search_query.lower() in profile['name'].lower()
        }
        
        if not filtered_doctors:
            st.warning("No doctors found matching your search.")
            filtered_doctors = DOCTOR_PROFILES
        
        # Doctor selection with enhanced display
        selected_specialty = st.selectbox(
            "Select Doctor's Specialty",
            list(filtered_doctors.keys())
        )
        
        # Display enhanced doctor profile
        doctor_profile = filtered_doctors[selected_specialty]
        st.markdown("### Doctor Profile")
        st.markdown(f"""
        <div class="doctor-profile">
        <strong>Name:</strong> {doctor_profile['name']}<br>
        <strong>Qualification:</strong> {doctor_profile['qualification']}<br>
        <strong>Experience:</strong> {doctor_profile['experience']}<br>
        <strong>Specialization:</strong> {doctor_profile['specialization']}<br>
        <strong>Bio:</strong> {doctor_profile['bio']}<br>
        <strong>Availability:</strong> {doctor_profile['availability']}<br>
        <strong>Languages:</strong> {', '.join(doctor_profile['languages'])}<br>
        <strong>Rating:</strong> ⭐ {doctor_profile['rating']}/5.0<br>
        <strong>Patients Seen:</strong> {doctor_profile['patients_seen']}+<br>
        <strong>Research Papers:</strong> {doctor_profile['research_papers']}<br>
        <strong>Awards:</strong><br>
        {''.join([f"• {award}<br>" for award in doctor_profile['awards']])}
        </div>
        """, unsafe_allow_html=True)
        
        # Add doctor statistics
        st.markdown("### Doctor Statistics")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Experience", doctor_profile['experience'])
            st.metric("Rating", f"⭐ {doctor_profile['rating']}")
        with col2:
            st.metric("Patients Seen", f"{doctor_profile['patients_seen']}+")
            st.metric("Research Papers", doctor_profile['research_papers'])
        
        # Add doctor availability calendar
        st.markdown("### Availability")
        st.info(f"Available: {doctor_profile['availability']}")
        
        # Add language proficiency
        st.markdown("### Languages")
        for lang in doctor_profile['languages']:
            st.markdown(f"• {lang}")
        
        # Add awards section
        st.markdown("### Awards & Recognition")
        for award in doctor_profile['awards']:
            st.markdown(f"🏆 {award}")
        
        # AI Model Selection
        st.title("🧠 AI Model Configuration")
        selected_model = st.selectbox(
            "Select AI Model",
            list(AI_MODELS.keys()),
            format_func=lambda x: f"{x} - {AI_MODELS[x]['description']}"
        )
        model_config = AI_MODELS[selected_model]
        
        # Voice Settings
        st.title("🎙️ Voice Settings")
        voice_enabled = st.checkbox("Enable Voice Features", value=True)
        
        if voice_enabled:
            st.info("Voice features are enabled. You can record your symptoms and listen to responses.")
            
            # Patient Voice Selection
            st.markdown("### Patient Voice")
            selected_patient_voice = st.selectbox(
                "Select Your Voice",
                list(PATIENT_VOICE.keys())
            )
            
            # Doctor Voice Preview
            st.markdown("### Doctor Voice Preview")
            if st.button("Preview Doctor's Voice"):
                preview_text = f"Hello, I'm {doctor_profile['name']}, your {selected_specialty}. How can I help you today?"
                audio_file = text_to_speech_advanced(preview_text, doctor_profile)
                if audio_file:
                    st.audio(audio_file)
            
            # Voice Customization
            st.markdown("### Voice Customization")
            if 'voice_settings' not in st.session_state:
                st.session_state.voice_settings = {
                    'speed': 1.0,
                    'pitch': 1.0,
                    'volume': 1.0,
                    'emphasis': 0.5
                }
            
            # Voice customization sliders
            st.session_state.voice_settings['speed'] = st.slider(
                "Speed (0.5x - 2.0x)",
                0.5, 2.0,
                st.session_state.voice_settings['speed'],
                0.1,
                key="voice_speed_main"
            )
            
            st.session_state.voice_settings['pitch'] = st.slider(
                "Pitch (0.5x - 2.0x)",
                0.5, 2.0,
                st.session_state.voice_settings['pitch'],
                0.1,
                key="voice_pitch_main"
            )
            
            st.session_state.voice_settings['volume'] = st.slider(
                "Volume (0.0 - 1.0)",
                0.0, 1.0,
                st.session_state.voice_settings['volume'],
                0.1,
                key="voice_volume_main"
            )
            
            st.session_state.voice_settings['emphasis'] = st.slider(
                "Emphasis (0.0 - 1.0)",
                0.0, 1.0,
                st.session_state.voice_settings['emphasis'],
                0.1,
                key="voice_emphasis_main"
            )
        
        # Appointment Calendar
        st.title("📅 Appointment Calendar")
        appointment_date = st.date_input(
            "Select Appointment Date",
            min_value=datetime.now().date(),
            value=datetime.now().date()
        )
        
        available_times = [
            "09:00 AM", "10:00 AM", "11:00 AM", "12:00 PM",
            "02:00 PM", "03:00 PM", "04:00 PM", "05:00 PM"
        ]
        
        appointment_time = st.selectbox(
            "Select Appointment Time",
            available_times
        )
        
        if st.button("Schedule Appointment"):
            st.success(f"Appointment scheduled with {doctor_profile['name']} on {appointment_date} at {appointment_time}")
        
        st.title("📋 Consultation History")
        
        # Add Excel download button at the top
        excel_filename = f"consultation_history_{datetime.now().strftime('%Y%m%d')}.xlsx"
        if os.path.exists(excel_filename):
            with open(excel_filename, "rb") as f:
                st.download_button(
                    label="📥 Download All Consultations (Excel)",
                    data=f,
                    file_name=excel_filename,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
        
        # Load consultation history
        consultation_history = load_consultation_history()
        
        # Add Patient Information Section
        with st.expander("👤 Patient Information", expanded=True):
            col1, col2 = st.columns(2)
            with col1:
                patient_name = st.text_input("Patient Name", key="patient_name_sidebar_form")
                patient_age = st.number_input("Age", min_value=0, max_value=120, value=30, key="patient_age_sidebar_form")
                patient_gender = st.selectbox("Gender", ["Male", "Female", "Other"], key="patient_gender_sidebar_form")
                patient_phone = st.text_input("Phone Number", key="patient_phone_sidebar_form")
            with col2:
                patient_email = st.text_input("Email", key="patient_email_sidebar_form")
                patient_address = st.text_area("Address", key="patient_address_sidebar_form")
                patient_blood_group = st.selectbox("Blood Group", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"], key="patient_blood_group_sidebar_form")
                patient_emergency_contact = st.text_input("Emergency Contact", key="patient_emergency_contact_sidebar_form")
        
        if consultation_history:
            # Create a DataFrame for better display
            df = pd.DataFrame(consultation_history)
            df['Date'] = pd.to_datetime(df['date'])
            df = df.sort_values('Date', ascending=False)
            
            # Display consultation history with patient details
            for _, row in df.iterrows():
                specialty = row.get('specialty', 'General Consultation')
                with st.expander(f"📅 {row['Date'].strftime('%Y-%m-%d %H:%M')} - {specialty}", expanded=False):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("**Patient Details:**")
                        st.write(f"Name: {row.get('patient_info', {}).get('name', 'N/A')}")
                        st.write(f"Age: {row.get('patient_info', {}).get('age', 'N/A')}")
                        st.write(f"Gender: {row.get('patient_info', {}).get('gender', 'N/A')}")
                        st.write(f"Blood Group: {row.get('patient_info', {}).get('blood_group', 'N/A')}")
                    with col2:
                        st.markdown("**Contact Information:**")
                        st.write(f"Phone: {row.get('patient_info', {}).get('phone', 'N/A')}")
                        st.write(f"Email: {row.get('patient_info', {}).get('email', 'N/A')}")
                        st.write(f"Emergency Contact: {row.get('patient_info', {}).get('emergency_contact', 'N/A')}")
                        st.write(f"Address: {row.get('patient_info', {}).get('address', 'N/A')}")
                        
                    st.markdown("**Consultation Details:**")
                    st.write(f"Specialty: {specialty}")
                    st.write(f"Query: {row.get('description', 'N/A')}")
                    st.write(f"Analysis: {row.get('analysis', 'N/A')}")
                    st.write(f"Doctor's Response: {row.get('response', 'N/A')}")
                    
                    # Add buttons for audio playback and report download
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if st.button("🔊 Listen to Analysis", key=f"listen_analysis_{row['Date'].strftime('%Y%m%d_%H%M')}"):
                            audio_file = text_to_speech_advanced(row.get('analysis', ''), doctor_profile)
                            if audio_file:
                                try:
                                    with open(audio_file, "rb") as f:
                                        audio_bytes = f.read()
                                    st.audio(audio_bytes, format="audio/mp3")
                                    try:
                                        os.unlink(audio_file)
                                    except:
                                        pass
                                except Exception as e:
                                    st.error(f"Error playing audio: {str(e)}")
                    
                    with col2:
                        if st.button("🔊 Listen to Response", key=f"listen_response_{row['Date'].strftime('%Y%m%d_%H%M')}"):
                            audio_file = text_to_speech_advanced(row.get('response', ''), doctor_profile)
                            if audio_file:
                                try:
                                    with open(audio_file, "rb") as f:
                                        audio_bytes = f.read()
                                    st.audio(audio_bytes, format="audio/mp3")
                                    try:
                                        os.unlink(audio_file)
                                    except:
                                        pass
                                except Exception as e:
                                    st.error(f"Error playing audio: {str(e)}")
                    
                    with col3:
                        if st.button("📥 Download Report", key=f"download_{row['Date'].strftime('%Y%m%d_%H%M')}"):
                            generate_pdf_report(row.get('analysis', ''), row.get('image_path', ''), row.get('description', ''), doctor_profile)
        else:
            st.info("No consultation history available yet.")
        
        # Advanced Options (Collapsible)
        with st.expander("⚙️ Advanced Settings", expanded=False):
            st.markdown("### Analysis Settings")
            temperature = st.slider(
                "Analysis Temperature", 
                0.0, 1.0, 
                model_config["temperature"], 
                0.1,
                key="analysis_temperature"
            )
            max_tokens = st.slider(
                "Max Tokens", 
                100, 2000, 
                model_config["max_tokens"], 
                100,
                key="max_tokens"
            )
            
            st.markdown("### Voice Customization")
            if voice_enabled:
                st.info("Customize the voice settings for a more personalized experience")
                
                # Voice customization sliders in advanced settings
                st.session_state.voice_settings['speed'] = st.slider(
                    "Speed (0.5x - 2.0x)",
                    0.5, 2.0,
                    st.session_state.voice_settings['speed'],
                    0.1,
                    key="voice_speed_advanced_settings_tab"
                )
                
                st.session_state.voice_settings['pitch'] = st.slider(
                    "Pitch (0.5x - 2.0x)",
                    0.5, 2.0,
                    st.session_state.voice_settings['pitch'],
                    0.1,
                    key="voice_pitch_advanced_settings_tab"
                )
                
                st.session_state.voice_settings['volume'] = st.slider(
                    "Volume (0.0 - 1.0)",
                    0.0, 1.0,
                    st.session_state.voice_settings['volume'],
                    0.1,
                    key="voice_volume_advanced_settings_tab"
                )
                
                st.session_state.voice_settings['emphasis'] = st.slider(
                    "Emphasis (0.0 - 1.0)",
                    0.0, 1.0,
                    st.session_state.voice_settings['emphasis'],
                    0.1,
                    key="voice_emphasis_advanced_settings_tab"
                )
                
                # Voice preview with custom settings
                if st.button("Preview Customized Voice"):
                    preview_text = f"Hello, I'm {doctor_profile['name']}, your {selected_specialty}. How can I help you today?"
                    audio_file = text_to_speech_advanced(preview_text, doctor_profile)
                    if audio_file:
                        try:
                            with open(audio_file, "rb") as f:
                                audio_bytes = f.read()
                            st.audio(audio_bytes, format="audio/mp3")
                            # Clean up the temporary file
                            try:
                                os.unlink(audio_file)
                            except:
                                pass
                        except Exception as e:
                            st.error(f"Error playing audio: {str(e)}")
                
                # Reset voice settings button
                if st.button("Reset Voice Settings"):
                    st.session_state.voice_settings = {
                        'speed': 1.0,
                        'pitch': 1.0,
                        'volume': 1.0,
                        'emphasis': 0.5
                    }
                    st.success("Voice settings reset to default values")
        
        # Clear chat button
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()
    
    # Main content
    st.title("🏥 AI Doctor Assistant")
    st.markdown("""
    <div style='background-color: #f0f2f6; padding: 20px; border-radius: 10px; margin-bottom: 20px;'>
        <h3 style='color: #1f77b4;'>Welcome to AI Doctor Assistant</h3>
        <p>Your comprehensive medical consultation system powered by advanced AI technology.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check API key
    if not check_api_key():
        return
    
    # Session state initialization
    if 'analysis' not in st.session_state:
        st.session_state.analysis = None
    if 'response' not in st.session_state:
        st.session_state.response = None
    if 'transcript' not in st.session_state:
        st.session_state.transcript = None
    if 'saved_file' not in st.session_state:
        st.session_state.saved_file = None
    if 'selected_consultation' not in st.session_state:
        st.session_state.selected_consultation = None
    
    # Create tabs for different consultation types with icons
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "💬 Text Consultation",
        "🔍 Image Analysis",
        "📊 Health Records",
        "⚕️ Advanced Features",
        "🎥 Live Consultation"
    ])
    
    with tab1:
        st.markdown("""
        <div style='background-color: #e8f4f8; padding: 15px; border-radius: 5px; margin-bottom: 15px;'>
            <h3>Text Consultation</h3>
            <p>Describe your symptoms or medical concerns in detail for a comprehensive analysis.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Display selected consultation
        if st.session_state.selected_consultation:
            st.markdown("### Selected Consultation")
            consultation_content = load_consultation(st.session_state.selected_consultation)
            st.text_area("Consultation Details", consultation_content, height=300)
            if st.button("Close Consultation"):
                st.session_state.selected_consultation = None
                st.rerun()
        
        # Input form with voice option
        with st.form(key="symptom_form"):
            st.markdown("### Describe your symptoms or medical concerns")
            
            # Voice input option
            col1, col2 = st.columns([3, 1])
            with col1:
                transcript = st.text_area("Be as detailed as possible for the best analysis:", height=150)
            with col2:
                if voice_enabled:
                    st.markdown("### Voice Input")
                    st.info("Click 'Start Recording' to begin voice input")
            
            # Form submit button
            submit_button = st.form_submit_button(label="Analyze Symptoms")
        
        # Voice recording section (outside the form)
        if voice_enabled:
            if st.button("🎤 Start Recording"):
                try:
                    with st.spinner("Recording... Speak now"):
                        recording, sample_rate = record_audio(duration=5)
                        if recording is not None:
                            audio_file = save_audio(recording, sample_rate, "temp_recording.wav")
                            if audio_file:
                                transcript = speech_to_text(audio_file)
                                if transcript:
                                    st.success("Voice input processed successfully!")
                                    st.session_state.transcript = transcript
                                    st.rerun()
                except Exception as e:
                    st.error(f"Error during voice recording: {str(e)}")
                    st.info("Please make sure your microphone is properly connected and accessible.")
        
        # Process the form
        if submit_button and transcript:
            st.session_state.transcript = transcript
            
            # Generate analysis with advanced settings
            st.session_state.analysis = analyze_symptoms(
                transcript,
                doctor_profile,
                model_config
            )
            
            if st.session_state.analysis:
                # Generate doctor's response
                st.session_state.response = generate_doctor_response(
                    st.session_state.analysis,
                    doctor_profile,
                    temperature=model_config["temperature"],
                    max_tokens=model_config["max_tokens"]
                )
        
        # Display results
        if st.session_state.analysis:
            st.markdown("### Medical Analysis")
            st.markdown('<div class="analysis-container">', unsafe_allow_html=True)
            st.markdown(st.session_state.analysis)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Text-to-speech option with advanced voice
            if voice_enabled:
                if st.button("🔊 Listen to Analysis", key="listen_analysis_1"):
                    audio_file = text_to_speech_advanced(st.session_state.analysis, doctor_profile)
                    if audio_file:
                        try:
                            with open(audio_file, "rb") as f:
                                audio_bytes = f.read()
                            st.audio(audio_bytes, format="audio/mp3")
                            # Clean up the temporary file
                            try:
                                os.unlink(audio_file)
                            except:
                                pass
                        except Exception as e:
                            st.error(f"Error playing audio: {str(e)}")
        
        if st.session_state.response:
            st.markdown("### Doctor's Response")
            st.markdown('<div class="response-container">', unsafe_allow_html=True)
            st.markdown(st.session_state.response)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Text-to-speech option with advanced voice
            if voice_enabled:
                if st.button("🔊 Listen to Response", key="listen_response_1"):
                    audio_file = text_to_speech_advanced(st.session_state.response, doctor_profile)
                    if audio_file:
                        try:
                            with open(audio_file, "rb") as f:
                                audio_bytes = f.read()
                            st.audio(audio_bytes, format="audio/mp3")
                            # Clean up the temporary file
                            try:
                                os.unlink(audio_file)
                            except:
                                pass
                        except Exception as e:
                            st.error(f"Error playing audio: {str(e)}")
        
        # Save consultation
        if st.session_state.analysis and st.session_state.response:
            if st.button("Save This Consultation"):
                consultation_data = {
                    'Date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'Specialty': selected_specialty,
                    'Analysis': st.session_state.analysis,
                    'Response': st.session_state.response,
                    'Query': st.session_state.transcript,
                    'Image Path': st.session_state.saved_file,
                    'Patient Name': st.session_state.get('patient_name_sidebar_form', 'N/A'),
                    'Age': st.session_state.get('patient_age_sidebar_form', 'N/A'),
                    'Gender': st.session_state.get('patient_gender_sidebar_form', 'N/A'),
                    'Phone': st.session_state.get('patient_phone_sidebar_form', 'N/A'),
                    'Email': st.session_state.get('patient_email_sidebar_form', 'N/A'),
                    'Address': st.session_state.get('patient_address_sidebar_form', 'N/A'),
                    'Blood Group': st.session_state.get('patient_blood_group_sidebar_form', 'N/A'),
                    'Emergency Contact': st.session_state.get('patient_emergency_contact_sidebar_form', 'N/A')
                }
                save_consultation(consultation_data)
                st.success("Consultation saved successfully!")
        
        # Reset button
        if st.session_state.analysis or st.session_state.response:
            if st.button("Start New Consultation"):
                st.session_state.analysis = None
                st.session_state.response = None
                st.session_state.transcript = None
                st.session_state.saved_file = None
                st.rerun()
    
    with tab2:
        st.markdown("""
        <div style='background-color: #e8f4f8; padding: 15px; border-radius: 5px; margin-bottom: 15px;'>
            <h3>Medical Image Analysis</h3>
            <p>Upload medical images or use your camera for AI-powered analysis and diagnosis.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Image input options
        image_source = st.radio(
            "Choose Image Source",
            ["Upload Image", "Use Camera"]
        )
        
        uploaded_image = None
        if image_source == "Upload Image":
            uploaded_image = st.file_uploader("Upload your medical image", type=["jpg", "jpeg", "png"])
        else:
            uploaded_image = st.camera_input("Take a photo")
        
        # Process the uploaded image
        if uploaded_image is not None:
            try:
                # Display the uploaded image
                st.image(uploaded_image, caption="Uploaded Image", use_column_width=True)
                
                # Convert the image to base64 for API processing
                image_bytes = uploaded_image.getvalue()
                encoded_image = base64.b64encode(image_bytes).decode('utf-8')
                
                # Add a text input for specific questions about the image
                query = st.text_area("What specific aspects of this image would you like me to analyze? (Optional)")
                
                if st.button("Analyze Image"):
                    with st.spinner("Analyzing image..."):
                        # Analyze the image using the GROQ API
                        analysis_result = analyze_image_with_query(query, encoded_image)
                        
                        if analysis_result:
                            # Display the analysis results
                            st.markdown("### Analysis Results")
                            st.markdown('<div class="analysis-container">', unsafe_allow_html=True)
                            st.markdown(analysis_result)
                            st.markdown('</div>', unsafe_allow_html=True)
                            
                            # Generate and offer PDF report
                            if st.button("Generate PDF Report"):
                                pdf_file = generate_pdf_report(
                                    analysis_result,
                                    uploaded_image.name,
                                    query,
                                    doctor_profile
                                )
                                if pdf_file:
                                    with open(pdf_file, "rb") as f:
                                        st.download_button(
                                            label="Download PDF Report",
                                            data=f,
                                            file_name=f"medical_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                                            mime="application/pdf"
                                        )
                        else:
                            st.error("Failed to analyze the image. Please try again.")
                
            except Exception as e:
                st.error(f"Error processing image: {str(e)}")
                st.info("Please make sure the image is in a supported format (JPG, JPEG, PNG) and try again.")
    
    with tab3:
        st.markdown("""
        <div style='background-color: #e8f4f8; padding: 15px; border-radius: 5px; margin-bottom: 15px;'>
            <h3>Health Records Management</h3>
            <p>Track your vital signs, medication history, and maintain comprehensive health records.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Health Records Sub-tabs
        health_tab1, health_tab2, health_tab3 = st.tabs([
            "📈 Vital Signs",
            "💊 Medication History",
            "📱 Emergency Contacts"
        ])
        
        with health_tab1:
            st.header("Vital Signs Tracking")
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Record New Vital Signs")
                vital_signs_data = {}
                for vital_sign in VITAL_SIGNS:
                    value = st.number_input(
                        f"{vital_sign} ({VITAL_SIGNS[vital_sign]['unit']})",
                        min_value=0.0,
                        max_value=500.0,
                        value=0.0
                    )
                    vital_signs_data[vital_sign] = value
                
                if st.button("Save Vital Signs"):
                    vital_signs_data['Date'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    if save_vital_signs([vital_signs_data]):
                        st.success("Vital signs saved successfully!")
            
            with col2:
                st.subheader("Vital Signs History")
                vital_signs_df = load_vital_signs()
                if not vital_signs_df.empty:
                    selected_vital_sign = st.selectbox(
                        "Select Vital Sign to View",
                        list(VITAL_SIGNS.keys())
                    )
                    fig = plot_vital_signs_history(vital_signs_df, selected_vital_sign)
                    if fig:
                        st.plotly_chart(fig)
        
        with health_tab2:
            st.header("Medication History")
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Add New Medication")
                medication_data = {
                    'Date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'Medication Name': st.text_input("Medication Name"),
                    'Category': st.selectbox("Category", MEDICATION_CATEGORIES),
                    'Dosage': st.text_input("Dosage"),
                    'Frequency': st.text_input("Frequency"),
                    'Notes': st.text_area("Notes")
                }
                
                if st.button("Save Medication"):
                    if save_medication_history([medication_data]):
                        st.success("Medication history saved successfully!")
            
            with col2:
                st.subheader("Medication History")
                medication_df = load_medication_history()
                if not medication_df.empty:
                    st.dataframe(medication_df)
        
        with health_tab3:
            st.header("Emergency Contact Information")
            emergency_contact = {
                'Name': st.text_input("Emergency Contact Name"),
                'Relationship': st.text_input("Relationship"),
                'Phone': st.text_input("Phone Number"),
                'Email': st.text_input("Email"),
                'Address': st.text_area("Address")
            }
            
            if st.button("Save Emergency Contact"):
                with open('emergency_contact.json', 'w') as f:
                    json.dump(emergency_contact, f)
                st.success("Emergency contact information saved successfully!")
    
    with tab4:
        st.markdown("""
        <div style='background-color: #e8f4f8; padding: 15px; border-radius: 5px; margin-bottom: 15px;'>
            <h3>Advanced Features</h3>
            <p>Access advanced medical tools and features for comprehensive healthcare management.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Advanced Features Sub-tabs
        adv_tab1, adv_tab2, adv_tab3 = st.tabs([
            "🔬 Lab Results",
            "📋 Medical Reports",
            "⚙️ Settings"
        ])
        
        with adv_tab1:
            st.header("Lab Results Management")
            st.info("Upload and track your laboratory test results")
            uploaded_lab = st.file_uploader("Upload Lab Report", type=["pdf", "jpg", "jpeg", "png"])
            if uploaded_lab:
                st.success("Lab report uploaded successfully!")
        
        with adv_tab2:
            st.header("Medical Reports")
            st.info("Generate and download comprehensive medical reports")
            if st.button("Generate Health Summary Report"):
                st.info("Generating your health summary report...")
                # Add report generation functionality here
        
        with adv_tab3:
            st.header("Advanced Settings")
            st.info("Customize your experience with advanced settings")
            
            # AI Model Settings
            st.subheader("AI Model Settings")
            model_temperature = st.slider("Model Temperature", 0.0, 1.0, 0.7)
            max_tokens = st.slider("Max Tokens", 100, 2000, 1000)
            
            # Voice Settings
            st.subheader("Voice Customization")
            st.info("Adjust voice parameters for a personalized experience")
            
            # Initialize voice settings in session state if not exists
            if 'voice_settings' not in st.session_state:
                st.session_state.voice_settings = {
                    'speed': 1.0,
                    'pitch': 1.0,
                    'volume': 1.0,
                    'emphasis': 0.5
                }
            
            # Voice customization sliders
            st.session_state.voice_settings['speed'] = st.slider(
                "Speed (0.5x - 2.0x)",
                0.5, 2.0,
                st.session_state.voice_settings['speed'],
                0.1,
                key="voice_speed_advanced_settings_tab"
            )
            
            st.session_state.voice_settings['pitch'] = st.slider(
                "Pitch (0.5x - 2.0x)",
                0.5, 2.0,
                st.session_state.voice_settings['pitch'],
                0.1,
                key="voice_pitch_advanced_settings_tab"
            )
            
            st.session_state.voice_settings['volume'] = st.slider(
                "Volume (0.0 - 1.0)",
                0.0, 1.0,
                st.session_state.voice_settings['volume'],
                0.1,
                key="voice_volume_advanced_settings_tab"
            )
            
            st.session_state.voice_settings['emphasis'] = st.slider(
                "Emphasis (0.0 - 1.0)",
                0.0, 1.0,
                st.session_state.voice_settings['emphasis'],
                0.1,
                key="voice_emphasis_advanced_settings_tab"
            )
            
            # Preview button for voice settings
            if st.button("Preview Voice Settings"):
                preview_text = f"Hello, I'm {doctor_profile['name']}, your {selected_specialty}. How can I help you today?"
                audio_file = text_to_speech_advanced(preview_text, doctor_profile)
                if audio_file:
                    try:
                        with open(audio_file, "rb") as f:
                            audio_bytes = f.read()
                        st.audio(audio_bytes, format="audio/mp3")
                        try:
                            os.unlink(audio_file)
                        except:
                            pass
                    except Exception as e:
                        st.error(f"Error playing audio: {str(e)}")
            
            # Reset voice settings button
            if st.button("Reset Voice Settings"):
                st.session_state.voice_settings = {
                    'speed': 1.0,
                    'pitch': 1.0,
                    'volume': 1.0,
                    'emphasis': 0.5
                }
                st.success("Voice settings reset to default values")
            
            # Display Settings
            st.subheader("Display Settings")
            dark_mode = st.checkbox("Dark Mode")
            font_size = st.select_slider(
                "Font Size",
                options=["Small", "Medium", "Large"],
                value="Medium"
            )

    with tab5:
        st.markdown("""
        <div style='background-color: #e8f4f8; padding: 15px; border-radius: 5px; margin-bottom: 15px;'>
            <h3>Live Consultation</h3>
            <p>Have a real-time conversation with your AI doctor. Get immediate responses and interactive medical advice.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Initialize chat history in session state
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        
        # Display chat history
        st.markdown("""
        <div class="chat-container">
        """, unsafe_allow_html=True)
        
        for message in st.session_state.chat_history:
            if message['role'] == 'user':
                st.markdown(f"""
                <div class="chat-message user-message">
                    <strong>You:</strong> {message['content']}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="chat-message doctor-message">
                    <strong>Dr. {doctor_profile['name']}:</strong> {message['content']}
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Chat input form
        with st.form(key="chat_form"):
            user_input = st.text_area("Type your message:", key="chat_input", height=100)
            submit_button = st.form_submit_button("Send")
        
        # Voice input button (outside the form)
        if voice_enabled:
            col1, col2 = st.columns([1, 4])
            with col1:
                if st.button("🎤 Voice Input", key="voice_input_button"):
                    try:
                        with st.spinner("Recording... Speak now"):
                            recording, sample_rate = record_audio(duration=5)
                            if recording is not None:
                                audio_file = save_audio(recording, sample_rate, "temp_recording.wav")
                                if audio_file:
                                    transcribed_text = speech_to_text(audio_file)
                                    if transcribed_text:
                                        st.success("Voice input processed successfully!")
                                        # Update the text area value through session state
                                        st.session_state.chat_input = transcribed_text
                                        st.experimental_rerun()
                    except Exception as e:
                        st.error(f"Error during voice recording: {str(e)}")
            with col2:
                st.info("Click the microphone button to record your message")
        
        # Process user input
        if submit_button and user_input:
            # Add user message to chat history
            st.session_state.chat_history.append({
                'role': 'user',
                'content': user_input
            })
            
            # Generate doctor's response
            with st.spinner("Doctor is typing..."):
                response = generate_doctor_response(
                    user_input,
                    doctor_profile,
                    temperature=model_config["temperature"],
                    max_tokens=model_config["max_tokens"]
                )
                
                if response:
                    # Add doctor's response to chat history
                    st.session_state.chat_history.append({
                        'role': 'assistant',
                        'content': response
                    })
                    
                    # Text-to-speech for doctor's response
                    if voice_enabled:
                        audio_file = text_to_speech_advanced(response, doctor_profile)
                        if audio_file:
                            try:
                                with open(audio_file, "rb") as f:
                                    audio_bytes = f.read()
                                st.audio(audio_bytes, format="audio/mp3")
                                try:
                                    os.unlink(audio_file)
                                except:
                                    pass
                            except Exception as e:
                                st.error(f"Error playing audio: {str(e)}")
        
        # Chat controls
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("🗑️ Clear Chat", key="clear_chat_button"):
                st.session_state.chat_history = []
                st.experimental_rerun()
        with col2:
            if st.button("💾 Save Consultation", key="save_consultation_button"):
                if st.session_state.chat_history:
                    consultation_data = {
                        'Date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        'Specialty': selected_specialty,
                        'Chat History': st.session_state.chat_history,
                        'Patient Name': st.session_state.get('patient_name_sidebar_form', 'N/A'),
                        'Age': st.session_state.get('patient_age_sidebar_form', 'N/A'),
                        'Gender': st.session_state.get('patient_gender_sidebar_form', 'N/A'),
                        'Phone': st.session_state.get('patient_phone_sidebar_form', 'N/A'),
                        'Email': st.session_state.get('patient_email_sidebar_form', 'N/A'),
                        'Address': st.session_state.get('patient_address_sidebar_form', 'N/A'),
                        'Blood Group': st.session_state.get('patient_blood_group_sidebar_form', 'N/A'),
                        'Emergency Contact': st.session_state.get('patient_emergency_contact_sidebar_form', 'N/A')
                    }
                    save_consultation(consultation_data)
                    st.success("Live consultation saved successfully!")
        with col3:
            if st.button("📥 Download Chat", key="download_chat_button"):
                if st.session_state.chat_history:
                    chat_text = "Live Consultation Transcript\n\n"
                    for message in st.session_state.chat_history:
                        role = "You" if message['role'] == 'user' else f"Dr. {doctor_profile['name']}"
                        chat_text += f"{role}: {message['content']}\n\n"
                    
                    st.download_button(
                        label="Download Chat Transcript",
                        data=chat_text,
                        file_name=f"live_consultation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                        mime="text/plain",
                        key="download_transcript_button"
                    )

if __name__ == "__main__":
    main() 