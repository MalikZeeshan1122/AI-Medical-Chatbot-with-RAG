import os
from datetime import datetime
from dotenv import load_dotenv
import groq

# Load environment variables
load_dotenv()

# Simple HTML interface
print("""
<!DOCTYPE html>
<html>
<head>
    <title>AI Doctor VoiceBot - Simple Interface</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; line-height: 1.6; }
        .container { max-width: 800px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 5px; }
        h1 { color: #2c3e50; }
        textarea { width: 100%; padding: 10px; margin: 10px 0; border-radius: 5px; border: 1px solid #ddd; }
        button { background: #3498db; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; }
        button:hover { background: #2980b9; }
        .section { margin: 20px 0; padding: 15px; border-radius: 5px; }
        .analysis { background-color: #f8f9fa; }
        .response { background-color: #e8f4f8; }
    </style>
</head>
<body>
    <div class="container">
        <h1>AI Doctor VoiceBot</h1>
        <p>Enter your medical concerns below:</p>
        <form action="/analyze" method="POST">
            <textarea name="transcript" rows="5" placeholder="Describe your symptoms or medical concerns..."></textarea>
            <button type="submit">Analyze</button>
        </form>
    </div>
</body>
</html>
""")

def analyze_patient_transcript(transcript):
    """Generate medical analysis based on patient transcript using GROQ"""
    if not transcript:
        return "No symptoms provided to analyze."
    
    try:
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            return "Error: GROQ API key not found. Please set it in the .env file."
            
        client = groq.Groq(api_key=api_key)
        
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
        
        return response.choices[0].message.content
    except Exception as e:
        return f"Error analyzing transcript: {str(e)}"

def generate_doctor_response(analysis):
    """Generate doctor's response based on the analysis using GROQ"""
    if not analysis:
        return "No analysis provided to generate a response."
    
    try:
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            return "Error: GROQ API key not found. Please set it in the .env file."
            
        client = groq.Groq(api_key=api_key)
        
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
        
        return response.choices[0].message.content
    except Exception as e:
        return f"Error generating response: {str(e)}"

# Just prints the content that would be returned if we were to analyze
print("<div class='container'><div class='section analysis'>")
print("<h2>Sample Medical Analysis</h2>")
sample_analysis = analyze_patient_transcript("I've been experiencing headaches for the past three days, mostly in the afternoon. I also feel a bit nauseous sometimes.")
print(f"<p>{sample_analysis.replace(chr(10), '<br>')}</p>")
print("</div>")

print("<div class='section response'>")
print("<h2>Sample Doctor's Response</h2>")
sample_response = generate_doctor_response(sample_analysis)
print(f"<p>{sample_response.replace(chr(10), '<br>')}</p>")
print("</div></div>")
print("</body></html>") 