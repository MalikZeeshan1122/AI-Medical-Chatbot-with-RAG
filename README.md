# AI Doctor VoiceBot

A command-line AI-powered medical consultation system that allows users to describe their symptoms and receive a medical analysis and doctor's response.

## Features

- Analyze patient symptoms using advanced AI models
- Generate professional doctor responses based on the analysis
- Save consultation records for future reference
- Simple command-line interface for easy use

## Setup

1. Make sure Python 3.8+ is installed on your system
2. Install required dependencies:
   ```
   pip install python-dotenv groq
   ```
3. Obtain a GROQ API key from [GROQ Console](https://console.groq.com/)
4. Set your API key in the `.env` file:
   ```
   GROQ_API_KEY=your_key_here
   ```

## Usage

Run the command-line version:
```
python doctor_cli.py
```

When prompted, describe your symptoms in as much detail as possible. Press Enter on an empty line when you're finished. The system will:

1. Analyze your symptoms
2. Provide a medical analysis
3. Generate a doctor's response
4. Offer to save the consultation

Type 'quit' at any point to exit the application.

## Important Disclaimer

This AI-generated assessment is for informational purposes only and does not constitute professional medical advice. Always consult with a qualified healthcare professional for proper diagnosis and treatment.

## Streamlit Version

For a web interface version with more features, use the Streamlit app:
```
streamlit run streamlit_app.py
```

## License

MIT 