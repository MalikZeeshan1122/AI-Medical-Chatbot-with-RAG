from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem
from reportlab.lib.enums import TA_JUSTIFY
import os

def create_project_layout():
    # Create the PDF document
    doc = SimpleDocTemplate(
        "AI_Doctor_VoiceBot_Project_Layout.pdf",
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )

    # Container for the 'Flowable' objects
    elements = []

    # Styles
    styles = getSampleStyleSheet()
    title_style = styles['Heading1']
    heading_style = styles['Heading2']
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        spaceBefore=6,
        spaceAfter=6,
        leading=16
    )

    # Title
    elements.append(Paragraph("AI Doctor VoiceBot Project Layout", title_style))
    elements.append(Spacer(1, 20))

    # Phase 1
    elements.append(Paragraph("Phase 1 - Setup the Brain of the Doctor (Multimodal LLM)", heading_style))
    phase1_items = [
        "Setup GROQ API key",
        "Convert image to required format",
        "Setup Multimodal LLM"
    ]
    phase1_list = [ListItem(Paragraph(item, normal_style)) for item in phase1_items]
    elements.append(ListFlowable(phase1_list, bulletType='bullet'))
    elements.append(Spacer(1, 15))

    # Phase 2
    elements.append(Paragraph("Phase 2 - Setup Voice of the Patient", heading_style))
    phase2_items = [
        "Setup Audio recorder (ffmpeg & portaudio)",
        "Setup Speech to Text (STT) model for transcription"
    ]
    phase2_list = [ListItem(Paragraph(item, normal_style)) for item in phase2_items]
    elements.append(ListFlowable(phase2_list, bulletType='bullet'))
    elements.append(Spacer(1, 15))

    # Phase 3
    elements.append(Paragraph("Phase 3 - Setup Voice of the Doctor", heading_style))
    phase3_items = [
        "Setup Text to Speech (TTS) model (gTTS & ElevenLabs)",
        "Use Model for Text output to Voice"
    ]
    phase3_list = [ListItem(Paragraph(item, normal_style)) for item in phase3_items]
    elements.append(ListFlowable(phase3_list, bulletType='bullet'))
    elements.append(Spacer(1, 15))

    # Phase 4
    elements.append(Paragraph("Phase 4 - Setup UI for the VoiceBot", heading_style))
    phase4_items = [
        "VoiceBot UI with Gradio"
    ]
    phase4_list = [ListItem(Paragraph(item, normal_style)) for item in phase4_items]
    elements.append(ListFlowable(phase4_list, bulletType='bullet'))

    # Build the PDF
    doc.build(elements)

if __name__ == "__main__":
    create_project_layout() 