from flask import Flask, render_template, request, jsonify, session, url_for, redirect, send_file
import os
import tempfile
import io
from datetime import datetime
from dotenv import load_dotenv
import groq
from groq import Groq
from gtts import gTTS
import uuid
import json
import base64

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", os.urandom(24).hex())

# Initialize session data structure
def init_session():
    if 'user_id' not in session:
        session['user_id'] = str(uuid.uuid4())
    if 'transcript' not in session:
        session['transcript'] = ""
    if 'analysis' not in session:
        session['analysis'] = ""
    if 'doctor_response' not in session:
        session['doctor_response'] = ""

# Main functions
def analyze_patient_transcript(transcript):
    """Generate medical analysis based on patient transcript using GROQ"""
    if not transcript:
        return None
    
    try:
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            return "Error: GROQ API key not found. Please set it in the .env file."
            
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
                {"role": "user", "content": f"Patient description: {transcript}\n\nPlease provide a detailed medical analysis."}
            ],
            temperature=0.3,
            max_tokens=800
        )
        
        analysis = response.choices[0].message.content
        return analysis
    except Exception as e:
        return f"Error analyzing transcript: {str(e)}"

def generate_doctor_response(analysis):
    """Generate doctor's response based on the analysis using GROQ"""
    if not analysis:
        return None
    
    try:
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            return "Error: GROQ API key not found. Please set it in the .env file."
            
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
        return doctor_response
    except Exception as e:
        return f"Error generating response: {str(e)}"

def text_to_speech_google(text):
    """Convert text to speech using Google TTS"""
    try:
        tts = gTTS(text=text, lang="en", slow=False)
        
        # Save to BytesIO object
        audio_bytes_io = io.BytesIO()
        tts.write_to_fp(audio_bytes_io)
        audio_bytes_io.seek(0)
        
        return audio_bytes_io
    except Exception as e:
        print(f"Error with Google TTS: {str(e)}")
        return None

# Routes
@app.route('/')
def index():
    init_session()
    return render_template('index.html')

@app.route('/symptoms', methods=['GET', 'POST'])
def symptoms():
    init_session()
    
    if request.method == 'POST':
        transcript = request.form.get('transcript', '')
        session['transcript'] = transcript
        return redirect(url_for('analyze'))
    
    return render_template('symptoms.html', transcript=session.get('transcript', ''))

@app.route('/analyze', methods=['GET', 'POST'])
def analyze():
    init_session()
    
    if request.method == 'POST':
        # Trigger analysis and response generation
        transcript = session.get('transcript', '')
        if transcript:
            session['analysis'] = analyze_patient_transcript(transcript)
            session['doctor_response'] = generate_doctor_response(session['analysis'])
            return redirect(url_for('results'))
    
    # If no transcript, redirect to symptoms
    if not session.get('transcript'):
        return redirect(url_for('symptoms'))
    
    return render_template('analyze.html', transcript=session.get('transcript', ''))

@app.route('/results')
def results():
    init_session()
    
    # If no analysis, redirect to analyze
    if not session.get('analysis'):
        return redirect(url_for('analyze'))
    
    return render_template('results.html', 
                           transcript=session.get('transcript', ''),
                           analysis=session.get('analysis', ''),
                           doctor_response=session.get('doctor_response', ''))

@app.route('/api/tts', methods=['POST'])
def api_tts():
    data = request.json
    text = data.get('text', '')
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    audio_bytes_io = text_to_speech_google(text)
    if audio_bytes_io:
        return send_file(audio_bytes_io, mimetype='audio/mp3')
    else:
        return jsonify({'error': 'Failed to generate speech'}), 500

@app.route('/reset')
def reset():
    # Clear session data
    session.pop('transcript', None)
    session.pop('analysis', None)
    session.pop('doctor_response', None)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True) 