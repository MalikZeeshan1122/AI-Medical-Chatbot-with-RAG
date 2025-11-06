#!/usr/bin/env python3
"""
AI Doctor VoiceBot - Command Line Interface
A simplified CLI version of the AI Doctor VoiceBot for medical consultation.
"""

import os
import sys
import time
from datetime import datetime
from dotenv import load_dotenv
import groq

# Load environment variables
load_dotenv()

# ANSI colors for terminal output
class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_color(text, color):
    """Print colored text if supported by the terminal"""
    print(f"{color}{text}{Colors.ENDC}")

def print_header():
    """Print the application header"""
    print("\n" + "=" * 80)
    print_color("AI DOCTOR VOICEBOT - CLI VERSION", Colors.BOLD)
    print("=" * 80)
    print("An AI-powered medical consultation system\n")

def check_api_key():
    """Check if GROQ API key is set"""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print_color("Error: GROQ API key not found!", Colors.FAIL)
        print("Please set your GROQ API key in a .env file like this:")
        print("GROQ_API_KEY=your_key_here")
        print("\nGet your API key from: https://console.groq.com/")
        return False
    return api_key

def analyze_symptoms(transcript):
    """Analyze patient symptoms using GROQ AI"""
    print_color("\nAnalyzing your symptoms...", Colors.BLUE)
    
    api_key = check_api_key()
    if not api_key:
        return None
    
    try:
        # Initialize the GROQ client
        client = groq.Groq(api_key=api_key)
        
        # Create the analysis prompt
        response = client.chat.completions.create(
            model="llama3-70b-8192",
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
        
        return response.choices[0].message.content
    except Exception as e:
        print_color(f"Error: {str(e)}", Colors.FAIL)
        return None

def generate_doctor_response(analysis):
    """Generate a doctor's response based on the analysis"""
    print_color("\nGenerating doctor's response...", Colors.BLUE)
    
    api_key = check_api_key()
    if not api_key:
        return None
    
    try:
        # Initialize the GROQ client
        client = groq.Groq(api_key=api_key)
        
        # Create the response prompt
        response = client.chat.completions.create(
            model="llama3-70b-8192",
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
        
        return response.choices[0].message.content
    except Exception as e:
        print_color(f"Error: {str(e)}", Colors.FAIL)
        return None

def save_consultation(transcript, analysis, response):
    """Save the consultation to a file"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"consultation_{timestamp}.txt"
    
    with open(filename, "w") as f:
        f.write("AI DOCTOR VOICEBOT - CONSULTATION RECORD\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 80 + "\n\n")
        
        f.write("PATIENT DESCRIPTION:\n")
        f.write("-" * 80 + "\n")
        f.write(transcript + "\n\n")
        
        f.write("MEDICAL ANALYSIS:\n")
        f.write("-" * 80 + "\n")
        f.write(analysis + "\n\n")
        
        f.write("DOCTOR'S RESPONSE:\n")
        f.write("-" * 80 + "\n")
        f.write(response + "\n\n")
        
        f.write("\nDISCLAIMER: This AI-generated assessment is for informational purposes only ")
        f.write("and does not constitute professional medical advice. Always consult with a ")
        f.write("qualified healthcare professional for proper diagnosis and treatment.\n")
    
    print_color(f"\nConsultation saved to {filename}", Colors.GREEN)
    return filename

def main():
    """Main function for the CLI application"""
    print_header()
    
    if not check_api_key():
        return
    
    print("Enter your medical concerns (type 'quit' to exit):")
    print_color("Describe your symptoms in detail for the best analysis.", Colors.WARNING)
    
    # Get user input
    print("\n> ", end="")
    lines = []
    while True:
        line = input()
        if line.lower() in ["quit", "exit", "q"]:
            if not lines:  # If no previous input
                return
            break
        if not line.strip() and lines:  # Empty line and we have previous input
            break
        lines.append(line)
        print("> ", end="")
    
    transcript = "\n".join(lines)
    
    if not transcript.strip():
        print_color("No symptoms provided. Exiting.", Colors.FAIL)
        return
    
    # Generate analysis
    print_color("\nProcessing your concerns...", Colors.BLUE)
    analysis = analyze_symptoms(transcript)
    
    if not analysis:
        print_color("Failed to generate analysis. Please try again later.", Colors.FAIL)
        return
    
    # Print analysis
    print_color("\nMEDICAL ANALYSIS:", Colors.BOLD)
    print("-" * 80)
    print(analysis)
    print("-" * 80)
    
    # Generate doctor's response
    response = generate_doctor_response(analysis)
    
    if not response:
        print_color("Failed to generate doctor's response. Please try again later.", Colors.FAIL)
        return
    
    # Print doctor's response
    print_color("\nDOCTOR'S RESPONSE:", Colors.BOLD)
    print("-" * 80)
    print(response)
    print("-" * 80)
    
    # Ask to save consultation
    print_color("\nWould you like to save this consultation? (y/n)", Colors.WARNING)
    save_choice = input().lower().strip()
    
    if save_choice in ["y", "yes"]:
        save_consultation(transcript, analysis, response)
    
    print_color("\nThank you for using AI Doctor VoiceBot!", Colors.GREEN)
    print_color("Remember: This is not a substitute for professional medical advice.", Colors.WARNING)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nApplication terminated by user.")
    except Exception as e:
        print_color(f"Error: {str(e)}", Colors.FAIL) 