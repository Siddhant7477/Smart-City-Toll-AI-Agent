import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Smart City Toll Dashboard",page_icon="🚗",layout="wide")

st.title("Smart City Automates Toll Enforcement Portal ")
st.subheader("Connected Vehicle Telemetry Core Scanner and Billing Interface")
st.markdown("---")

st.sidebar.header("Toll Station Controls")
vehicel_id = st.sidebar.text_input("Scan Vehicle License Plate ID:",value = "MH-12-JU-0622")

st.sidebar.markdown(""" 
 1.Enter the vehicle registration ID scanned at the gate.
 2.Please upload the extracted internal.csv telemetry log file.
 3.Click 'Process Invoice' to initiate the AI reasoning loop.
 """)

col1,col2 = st.columns(2)

with col1:
    st.header("Step 1: Extract Telemetry Data")
    vehicle_id = st.text_input(label="Enter Vehicle ID", placeholder="e.g. MH12AB1234")
    uploaded_file = st.file_uploader(label="Upload Onboard Recorder Log(.csv)", type=["csv"])

    if uploaded_file is not None:
        st.success("File uploaded successfully into scanner memory buffers")
        df_preview = pd.read_csv(uploaded_file)
        st.dataframe(df_preview, use_container_width=True)
        uploaded_file.seek(0)
with col2:
    st.header("Step2:AI Toll Inspector Slip")
    if uploaded_file is not None:
        if st.button(label="Process Toll & Run Deductions", type="primary"):
            with st.spinner("Agent evaluating laws, processing logs, and running calculations..."):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "text/csv")}
                    params = {"vechile_id": vehicle_id}
                    backend_api_url =  "http://127.0.0.1:8001/proces_toll/"


                    api_response = requests.post(backend_api_url, params=params, files=files)

                    if api_response.status_code == 200:
                        data = api_response.json()

                        if data.get("status") == "success":
                            st.success("Toll processing workflow has completed successfully.")
                            st.markdown("**Official Toll Audit Log Report**")
                            st.info(data.get("report"))

                        else:
                            st.error(f"Backend engine refusal: {data.get('message')}")

                    else:
                        st.error(f"HTTP Connection Failure Code: {api_response.status_code}")

                except Exception as e:
                    st.error(f"FastAPI backend API service could not connect. It is offline. Detail: {e}")

    else:
        st.info("Awaiting sensor technology log update from the left input deck panel")