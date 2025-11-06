# Getting Started with AI Doctor VoiceBot

This guide will help you quickly get up and running with AI Doctor VoiceBot.

## 1. Quick Start (5 Minutes)

### Prerequisites
- Python 3.8 or higher
- A GROQ API key (get one at https://console.groq.com/)

### Setup

1. **Run the setup script**
   ```bash
   python setup.py
   ```

2. **Set your API key**
   Edit the `.env` file and replace `your_groq_api_key_here` with your actual GROQ API key

3. **Run the Voice of the Doctor**
   ```bash
   python voice_of_the_doctor.py
   ```

4. **Use text-only mode**
   If you don't have FFmpeg or PortAudio installed, the application will automatically run in text-only mode.

## 2. Understanding the Different Modes

### Text-Only Mode
- Available for everyone, even without audio dependencies
- Enter your medical concerns as text
- Get AI-generated doctor responses

### Voice Recording Mode (requires FFmpeg and PortAudio)
- Record your medical concerns using your microphone
- Transcribe the recording
- Get AI-generated doctor responses with optional audio playback

### Direct Speech Recognition Mode (requires microphone only)
- Speak directly to the application using your microphone
- Get real-time transcription using Google's speech recognition
- No need to manually type what was said

### Text Analysis with Audio Playback Options
- Enter your medical concerns as text
- Listen to the doctor's response through:
  - High-quality online speech with ElevenLabs (requires API key)
  - Offline speech with pyttsx3 (no internet needed)
  - Basic speech with gTTS (fallback option)

## 3. Getting the Most Out of AI Doctor VoiceBot

### Best Practices for Medical Queries
- Be specific about symptoms, their duration, and severity
- Mention any relevant medical history or medications
- Describe how symptoms affect your daily life

### Example:
> "I've been experiencing a dull headache behind my eyes for the past 3 days, along with some nausea in the mornings. I don't usually get headaches, and I'm currently taking antihistamines for seasonal allergies."

### Interpreting Responses
- The AI provides general medical information, not personalized medical advice
- Always consult with a real healthcare professional for diagnosis and treatment
- Use this tool to better understand medical concepts and prepare for doctor visits

## 4. Troubleshooting Common Issues

### Application won't start
- Ensure you have Python 3.8+ installed (`python --version`)
- Make sure your GROQ API key is correctly set in the `.env` file
- Check that you've installed the required dependencies (`pip install -r requirements.txt`)

### Audio issues
- If you can't record audio, install PortAudio as described in the README
- If you can't hear responses, install FFmpeg as described in the README
- Check your system's microphone and speaker settings

## 5. Next Steps

- Try the Brain of the Doctor for medical image analysis: `python brain_of_the_doctor.py`
- Explore the code to understand how it works
- Consider contributing improvements or reporting issues

Remember: This application is for educational purposes and should not replace professional medical advice. 