import streamlit as st
import os
from utils.api_client import F1APIClient
from components.chat_interface import render_chat_interface

# Page config
st.set_page_config(
    page_title="F1 Chat Assistant",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Custom CSS - Better colors
st.markdown("""
    <style>
    /* Main background */
    .main {
        background-color: #0a0a0a;
    }
    
    /* App background gradient */
    .stApp {
        background: linear-gradient(to bottom, #1a1a1a, #0a0a0a);
    }
    
    /* Headers - F1 Red */
    h1 {
        color: #e10600 !important;
    }
    
    h2, h3 {
        color: #ffffff !important;
    }
    
    /* Chat messages */
    .stChatMessage {
        background-color: #1a1a1a !important;
        border-radius: 10px;
        border: 1px solid #333;
    }
    
    /* All text white */
    .stMarkdown, p, span, div {
        color: #ffffff !important;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #0f0f0f;
    }
    
    /* Buttons */
    .stButton button {
        background-color: #e10600;
        color: white !important;
        border: none;
        border-radius: 5px;
    }
    
    .stButton button:hover {
        background-color: #ff0800;
    }
    
    /* Input boxes */
    .stTextInput input, .stChatInput input {
        background-color: #1a1a1a !important;
        color: #ffffff !important;
        border: 1px solid #333 !important;
    }
    
    /* Success/Error messages */
    .stSuccess {
        background-color: #1a3a1a !important;
        color: #ffffff !important;
    }
    
    .stError {
        background-color: #3a1a1a !important;
        color: #ffffff !important;
    }
    
    /* Radio buttons */
    .stRadio label {
        color: #ffffff !important;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #1a1a1a !important;
        color: #ffffff !important;
    }
    
    /* Captions */
    .stCaption {
        color: #999999 !important;
    }
    
    /* JSON viewer - dark background with green text (hacker style) */
    [data-testid="stJson"] {
        background-color: #0a0a0a !important;
        color: #00ff00 !important;
        border: 1px solid #333 !important;
        padding: 10px !important;
        border-radius: 5px !important;
    }
    
    [data-testid="stJson"] pre {
        color: #00ff00 !important;
        background-color: #0a0a0a !important;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize API client
api_client = F1APIClient()

# Sidebar
with st.sidebar:
    st.title("🏁 F1 Chat Assistant")
    st.caption("2026 Season Ready")
    st.markdown("---")
    
    # Check backend status
    try:
        status = api_client.get_status()
        st.success("✅ Backend Connected")
        
        with st.expander("🔧 System Status", expanded=False):
            st.json(status)
    
    except Exception as e:
        st.error("❌ Backend Disconnected")
        st.warning("Make sure to run: `docker compose up`")
        st.stop()
    
    st.markdown("---")
    
    # Mode selector (for future)
    mode = st.radio(
        "Mode",
        ["💬 Chat", "🎮 Trivia (Coming Soon)", "📊 Stats (Coming Soon)"],
        index=0
    )
    
    st.markdown("---")
    
    # Clear conversation button
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        if "conversation_id" in st.session_state:
            try:
                api_client.clear_conversation(st.session_state.conversation_id)
            except:
                pass
        st.session_state.messages = []
        st.session_state.conversation_id = None
        st.rerun()
    
    st.markdown("---")
    st.caption("Ask about F1 history through 2024")
    st.caption("General 2026 regulation concepts")

# Main content
st.title("Formula 1 Chat Assistant")
st.markdown("Ask me anything about F1 racing, drivers, teams, and history!")

# Render chat interface
if mode == "💬 Chat":
    render_chat_interface(api_client)
else:
    st.info("This feature is coming soon!")

# Footer
st.markdown("---")
st.caption("F1 Chat Assistant v1.0")