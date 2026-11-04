import streamlit as st
import pandas as pd
import requests

st.set_page_config(page_title="Certificate Automation Platform", page_icon="🎓", layout="centered")

st.title("🎓 Bulk Certificate Issuer")
st.markdown("Upload student data once to automate individualized certificate generation and email distribution.")

# 1. File Upload & Cleaning
st.header("1. Upload Student Data")
uploaded_file = st.file_uploader("Upload CSV or Excel file", type=["csv", "xlsx"])

if uploaded_file:
    try:
        # Read the file based on extension
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
            
        # Basic Data Cleaning
        df.dropna(how='all', inplace=True) # Remove completely empty rows
        df.columns = df.columns.str.strip() # Remove whitespace from headers
        
        # CRITICAL FIX: Convert all columns to object type to safely insert "N/A" into numeric/date columns
        df = df.astype(object)
        df.fillna("N/A", inplace=True) # Handle missing values gracefully
        
        st.success(f"Data loaded and cleaned. Found {len(df)} records.")
        st.dataframe(df.head(), use_container_width=True)

        # 2. Domain and Achievement Configuration
        st.header("2. Certificate Configuration")
        col1, col2 = st.columns(2)
        with col1:
            x_domains = st.number_input("Number of Domains (x)", min_value=1, value=1, step=1)
        with col2:
            y_achievements = st.number_input("Types of Achievements (y)", min_value=1, value=1, step=1)

        expected_images = x_domains * y_achievements

        # 3. Upload Certificate Templates
        st.header("3. Upload Templates")
        st.caption(f"Requires exactly {expected_images} images based on your configuration.")
        
        uploaded_images = st.file_uploader(
            "Upload empty certificate templates", 
            type=["png", "jpg", "jpeg"], 
            accept_multiple_files=True
        )

        if uploaded_images:
            if len(uploaded_images) != expected_images:
                st.warning(f"Expected {expected_images} images (Domains × Achievements). You uploaded {len(uploaded_images)}.")
            else:
                st.success("Template count matches configuration.")

                # 4. n8n Webhook Integration
                st.header("4. Trigger Generation")
                webhook_url = st.text_input("n8n Webhook URL", placeholder="https://pokemon17.app.n8n.cloud/webhook/...")

                if st.button("Send to n8n Workflow", type="primary"):
                    if not webhook_url:
                        st.error("Please enter a valid webhook URL.")
                    else:
                        with st.spinner("Transmitting batch to n8n..."):
                            # Prepare the payload
                            files = []
                            
                            # Convert DataFrame to CSV for the webhook
                            csv_buffer = df.to_csv(index=False).encode('utf-8')
                            files.append(('student_data', ('cleaned_data.csv', csv_buffer, 'text/csv')))

                            # Append all image templates
                            for img in uploaded_images:
                                files.append(('templates', (img.name, img.getvalue(), img.type)))

                            # Append metadata payload
                            data = {
                                'domains': x_domains,
                                'achievements': y_achievements
                            }

                            # Send HTTP POST to n8n
                            try:
                                response = requests.post(webhook_url, files=files, data=data)
                                
                                if response.status_code == 200:
                                    st.success("Batch successfully sent to n8n for processing!")
                                    
                                    # Handle and display final output from n8n
                                    if response.text:
                                        with st.expander("View Final Output from n8n", expanded=True):
                                            if "application/json" in response.headers.get("Content-Type", ""):
                                                st.json(response.json())
                                            else:
                                                st.markdown(response.text)
                                else:
                                    st.error(f"n8n returned an error: Status {response.status_code}")
                                    st.text(response.text)
                                    
                            except requests.exceptions.RequestException as e:
                                st.error(f"Connection failed. Ensure the n8n webhook is active. Details: {e}")
                                
    except Exception as e:
        st.error(f"Failed to process file. Check your data format. Details: {e}")
