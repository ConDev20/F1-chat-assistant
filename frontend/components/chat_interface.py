import streamlit as st
from typing import Optional

def render_chat_interface(api_client, conversation_id: Optional[str] = None):
    """Render the main chat interface"""
    
    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "conversation_id" not in st.session_state:
        st.session_state.conversation_id = conversation_id
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Show metadata for assistant messages
            if message["role"] == "assistant" and "metadata" in message:
                with st.expander("ℹ️ Details", expanded=False):
                    meta = message["metadata"]
                    st.caption(f"Model: {meta.get('model_used', 'Unknown')}")
                    if meta.get("tokens_used"):
                        st.caption(f"Tokens: {meta['tokens_used']}")
    
    # Chat input
    if prompt := st.chat_input("Ask me anything about F1..."):
        # Add user message to chat
        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get AI response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = api_client.send_message(
                        message=prompt,
                        conversation_id=st.session_state.conversation_id
                    )
                    
                    # Update conversation ID
                    st.session_state.conversation_id = response["conversation_id"]
                    
                    # Display response
                    st.markdown(response["response"])
                    
                    # Add to message history
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response["response"],
                        "metadata": {
                            "model_used": response.get("model_used"),
                            "tokens_used": response.get("tokens_used")
                        }
                    })
                    
                except Exception as e:
                    st.error(f"Error: {str(e)}")
                    st.info("💡 Make sure the backend is running and your API keys are set!")
    
    return st.session_state.conversation_id