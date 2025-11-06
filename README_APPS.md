# AI Doctor VoiceBot Web Applications

This repository contains two web application implementations of the AI Doctor VoiceBot:

1. **Streamlit App**: A simple, interactive web interface built with Streamlit
2. **Flask App**: A more traditional web application with a responsive UI

Both applications provide the same core functionality, allowing users to:
- Enter their medical concerns/symptoms
- Receive an AI-generated medical analysis
- Get a doctor-like response with recommendations
- Listen to the doctor's response through text-to-speech

## Requirements

Both applications require the following:
- Python 3.8+
- GROQ API key
- Required Python packages (see below)

## Streamlit Application

### Setup

1. Install the required packages:
```bash
pip install streamlit groq python-dotenv pyttsx3 gtts SpeechRecognition
```

2. Set up your environment variables by creating a `.env` file:
```
GROQ_API_KEY=your_groq_api_key_here
```

3. Run the Streamlit app:
```bash
streamlit run streamlit_app.py
```

4. Open your browser at the URL provided in the terminal (typically http://localhost:8501)

### Features

- Real-time interface with immediate updates
- Speech recognition for verbal symptom input
- Text-to-speech for listening to the doctor's response
- Settings sidebar for configuring API keys and voice options
- Mobile-friendly responsive design

## Flask Application

### Setup

1. Install the required packages:
```bash
pip install flask groq python-dotenv gtts
```

2. Set up your environment variables by creating a `.env` file:
```
GROQ_API_KEY=your_groq_api_key_here
SECRET_KEY=random_secret_key_for_flask_sessions
```

3. Run the Flask app:
```bash
python app.py
```

4. Open your browser at http://localhost:5000

### Features

- Multi-page web application
- Progress indicator showing consultation stage
- Bootstrap-based responsive design
- Audio playback of doctor's response
- Mobile-friendly interface

## Project Structure

```
.
├── app.py                  # Flask application
├── streamlit_app.py        # Streamlit application
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (create this)
├── templates/              # Flask HTML templates
│   ├── index.html
│   ├── symptoms.html
│   ├── analyze.html
│   └── results.html
├── static/                 # Static assets for Flask app
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
└── README_APPS.md          # This file
```

## Differences Between the Applications

### Streamlit App
- Simpler to set up and run
- Single-page application
- Real-time interactivity with minimal code
- Built-in components for common UI elements
- Automatic session state management

### Flask App
- More customizable UI with separate HTML templates
- Better performance for production deployments
- Traditional multi-page web application flow
- More control over styling and JavaScript functionality
- More suitable for embedding in larger applications

## Deployment Options

### Streamlit App
- [Streamlit Cloud](https://streamlit.io/cloud)
- Heroku
- Any platform supporting Python web applications

### Flask App
- Heroku
- AWS (EC2, Elastic Beanstalk)
- Google Cloud (App Engine)
- Microsoft Azure
- Any platform supporting WSGI applications

## Troubleshooting

### Common Issues

1. **API Key Problems**
   - Make sure your GROQ API key is valid and has sufficient credits
   - Check that the .env file is in the correct location
   - Verify that python-dotenv is loading the variables correctly

2. **Audio Issues**
   - Speech recognition requires a working microphone
   - Text-to-speech requires working speakers
   - pyttsx3 may have different behavior across platforms

3. **Browser Compatibility**
   - Audio recording requires user permission in the browser
   - Some browsers have stricter security for audio access

### Getting Help

If you encounter issues, check the console logs for error messages and refer to the official documentation for each library:

- [Streamlit Documentation](https://docs.streamlit.io/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [GROQ API Documentation](https://console.groq.com/docs/quickstart) 