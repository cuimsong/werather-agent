import streamlit as st
import requests
import json

# Page config
st.set_page_config(
    page_title="MCP Agent",
    page_icon="🤖",
    layout="wide"
)

# Title
st.title("🤖 MCP Agent")
st.markdown("---")

# API endpoint
API_URL = "http://localhost:8000/chat"

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask me anything..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get AI response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            # Call API
            response = requests.post(
                API_URL,
                json={"message": prompt},
                stream=False
            )
            
            if response.status_code == 200:
                data = response.json()
                full_response = data.get("content", "Sorry, no response.")
                # If there's an error, show it
                if data.get("status") == "error" and data.get("error"):
                    full_response = f"❌ Error: {data.get('error')}"
                message_placeholder.markdown(full_response)
            else:
                try:
                    error_data = response.json()
                    error_msg = error_data.get("detail", str(response.status_code))
                except:
                    error_msg = str(response.status_code)
                message_placeholder.error(f"Error: {error_msg}")
                
        except Exception as e:
            message_placeholder.error(f"Connection error: {str(e)}")
            st.info("Make sure backend API is running at http://localhost:8000")
    
    # Add assistant response
    st.session_state.messages.append({"role": "assistant", "content": full_response})

# Sidebar with info
with st.sidebar:
    st.markdown("### 📋 Available Tools")
    st.markdown("- 🌤️ Query Weather")
    st.markdown("- 💡 Get Weather Tips")
    st.markdown("- 📝 Write to File")
    
    st.markdown("---")
    st.markdown("### ⚙️ Settings")
    st.markdown("Backend: http://localhost:8000")
    
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()
