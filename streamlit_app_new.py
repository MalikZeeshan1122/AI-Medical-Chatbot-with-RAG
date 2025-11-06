import streamlit as st
import pandas as pd
import openpyxl
import os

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

def main():
    # ... existing code ...
    
    # Add Patient Information Section
    with st.expander("👤 Patient Information", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            patient_name = st.text_input("Patient Name", key="patient_name")
            patient_age = st.number_input("Age", min_value=0, max_value=120, value=30, key="patient_age")
            patient_gender = st.selectbox("Gender", ["Male", "Female", "Other"], key="patient_gender")
            patient_phone = st.text_input("Phone Number", key="patient_phone")
        with col2:
            patient_email = st.text_input("Email", key="patient_email")
            patient_address = st.text_area("Address", key="patient_address")
            patient_blood_group = st.selectbox("Blood Group", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"], key="patient_blood_group")
            patient_emergency_contact = st.text_input("Emergency Contact", key="patient_emergency_contact")
    
    st.markdown("### 📋 Consultation History")
    consultation_history = load_consultation_history()
    
    if consultation_history:
        # Create a DataFrame for better display
        df = pd.DataFrame(consultation_history)
        df['Date'] = pd.to_datetime(df['Date'])
        df = df.sort_values('Date', ascending=False)
        
        # Display consultation history with patient details
        for _, row in df.iterrows():
            with st.expander(f"📅 {row['Date'].strftime('%Y-%m-%d %H:%M')} - {row['Specialty']}", expanded=False):
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Patient Details:**")
                    st.write(f"Name: {row.get('Patient Name', 'N/A')}")
                    st.write(f"Age: {row.get('Age', 'N/A')}")
                    st.write(f"Gender: {row.get('Gender', 'N/A')}")
                    st.write(f"Blood Group: {row.get('Blood Group', 'N/A')}")
                with col2:
                    st.markdown("**Contact Information:**")
                    st.write(f"Phone: {row.get('Phone', 'N/A')}")
                    st.write(f"Email: {row.get('Email', 'N/A')}")
                    st.write(f"Emergency Contact: {row.get('Emergency Contact', 'N/A')}")
                    st.write(f"Address: {row.get('Address', 'N/A')}")
                
                st.markdown("**Consultation Details:**")
                st.write(f"Specialty: {row['Specialty']}")
                st.write(f"Query: {row['Query']}")
                st.write(f"Analysis: {row['Analysis']}")
                st.write(f"Doctor's Response: {row['Response']}")
                
                # Add buttons for audio playback and report download
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("🔊 Listen to Analysis", key=f"listen_analysis_{row['Date'].strftime('%Y%m%d_%H%M')}"):
                        audio_file = text_to_speech_advanced(row['Analysis'], doctor_profile)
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
                        audio_file = text_to_speech_advanced(row['Response'], doctor_profile)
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
                        generate_pdf_report(row)
    else:
        st.info("No consultation history available yet.")
    
    # ... rest of the code ... 