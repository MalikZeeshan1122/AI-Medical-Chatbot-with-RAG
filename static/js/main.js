/**
 * AI Doctor VoiceBot - Main JavaScript
 */

// DOM Elements
const analysisForm = document.getElementById('analysisForm');
const loadingAnimation = document.getElementById('loadingAnimation');
const analyzeButton = document.getElementById('analyzeButton');
const playButton = document.getElementById('playButton');
const audioPlayer = document.getElementById('audioPlayer');
const loadingAudio = document.getElementById('loadingAudio');

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeComponents();
});

// Initialize all components
function initializeComponents() {
    setupAnalysisForm();
    setupAudioControls();
}

// Set up form submission behavior
function setupAnalysisForm() {
    if (analysisForm) {
        analysisForm.addEventListener('submit', function() {
            if (analyzeButton) {
                analyzeButton.disabled = true;
            }
            if (loadingAnimation) {
                loadingAnimation.style.display = 'block';
            }
        });
    }
}

// Set up audio playback controls
function setupAudioControls() {
    if (playButton) {
        playButton.addEventListener('click', generateSpeech);
    }
}

// Generate speech from text
function generateSpeech() {
    const responseContent = document.getElementById('responseContent');
    
    if (!responseContent) {
        console.error('Response content element not found');
        return;
    }
    
    const responseText = responseContent.innerText;
    
    if (!responseText) {
        console.error('No response text to synthesize');
        return;
    }
    
    // Show loading indicator and disable button
    if (playButton) {
        playButton.disabled = true;
    }
    if (loadingAudio) {
        loadingAudio.style.display = 'block';
    }
    if (audioPlayer) {
        audioPlayer.innerHTML = '';
    }
    
    // Make API call to generate speech
    fetch('/api/tts', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ text: responseText })
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        return response.blob();
    })
    .then(audioBlob => {
        if (!audioPlayer) {
            console.error('Audio player element not found');
            return;
        }
        
        // Create audio element
        const audioUrl = URL.createObjectURL(audioBlob);
        const audio = document.createElement('audio');
        audio.controls = true;
        audio.src = audioUrl;
        audio.className = 'w-100';
        
        // Add to page
        audioPlayer.innerHTML = '';
        audioPlayer.appendChild(audio);
        
        // Hide loading indicator
        if (loadingAudio) {
            loadingAudio.style.display = 'none';
        }
        if (playButton) {
            playButton.disabled = false;
        }
        
        // Auto-play
        audio.play();
    })
    .catch(error => {
        console.error('Error generating speech:', error);
        
        if (loadingAudio) {
            loadingAudio.style.display = 'none';
        }
        if (playButton) {
            playButton.disabled = false;
        }
        if (audioPlayer) {
            audioPlayer.innerHTML = '<div class="alert alert-danger">Error generating speech. Please try again.</div>';
        }
    });
} 