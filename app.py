import streamlit as st
import os
import sys
from pathlib import Path
import json
from datetime import datetime
import uuid

# Add src to path for imports
sys.path.append(str(Path(__file__).parent / "src"))

from modules.pdf_processor import PDFProcessor
from modules.youtube_extractor import YouTubeExtractor
from modules.gemini_client import GeminiClient
from modules.chat_manager import ChatManager
from utils.helpers import load_environment_variables
from config.settings import AppConfig

# Load environment variables
load_environment_variables()

# Initialize configuration
config = AppConfig()

# Page configuration
st.set_page_config(
    page_title="AI Content Summarizer & Chat Platform",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
def load_css():
    css_file = "assets/css/style.css"
    if os.path.exists(css_file):
        with open(css_file, "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    if "chat_sessions" not in st.session_state:
        st.session_state.chat_sessions = {}
    if "current_chat_id" not in st.session_state:
        st.session_state.current_chat_id = None
    if "gemini_client" not in st.session_state:
        st.session_state.gemini_client = None
    if "chat_manager" not in st.session_state:
        st.session_state.chat_manager = None

# Initialize components
def init_components():
    if st.session_state.gemini_client is None:
        try:
            st.session_state.gemini_client = GeminiClient()
            st.session_state.chat_manager = ChatManager(st.session_state.gemini_client)
        except Exception as e:
            st.error(f"Failed to initialize Gemini client: {str(e)}")
            st.stop()

# Create new chat session
def create_new_chat():
    chat_id = str(uuid.uuid4())
    chat_name = f"Chat {len(st.session_state.chat_sessions) + 1}"
    st.session_state.chat_sessions[chat_id] = {
        "name": chat_name,
        "created_at": datetime.now().isoformat(),
        "messages": [],
        "extracted_content": "",
        "uploaded_files": []
    }
    st.session_state.current_chat_id = chat_id
    return chat_id

# Get current chat
def get_current_chat():
    if st.session_state.current_chat_id and st.session_state.current_chat_id in st.session_state.chat_sessions:
        return st.session_state.chat_sessions[st.session_state.current_chat_id]
    return None

# Save chat session
def save_chat_session(chat_id, message):
    if chat_id in st.session_state.chat_sessions:
        st.session_state.chat_sessions[chat_id]["messages"].append(message)

# Add quick action result to chat
def add_quick_action_to_chat(action_type, result):
    if st.session_state.current_chat_id:
        # Add system message for the action
        action_message = {
            "role": "assistant",
            "content": f"**{action_type}**\n\n{result}",
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "type": "quick_action"
        }
        save_chat_session(st.session_state.current_chat_id, action_message)

# Sidebar for chat management
def render_sidebar():
    with st.sidebar:
        st.title(" AI Content Platform")
        
        # Chat Management Section
        st.header(" Chat Sessions")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            if st.button(" New Chat", use_container_width=True):
                create_new_chat()
                st.rerun()
        
        with col2:
            if st.button("", use_container_width=True):
                st.session_state.chat_sessions = {}
                st.session_state.current_chat_id = None
                st.rerun()
        
        # Chat History
        if st.session_state.chat_sessions:
            st.subheader(" Chat History")
            for chat_id, chat_data in st.session_state.chat_sessions.items():
                is_current = chat_id == st.session_state.current_chat_id
                button_style = "" if is_current else ""
                
                # Show content indicator
                content_indicator = ""
                if chat_data.get("extracted_content"):
                    content_indicator = " "
                
                if st.button(f"{button_style} {chat_data['name']}{content_indicator}", key=f"chat_{chat_id}", use_container_width=True):
                    st.session_state.current_chat_id = chat_id
                    st.rerun()
                
                # Show message count and content info
                msg_count = len(chat_data['messages'])
                file_count = len(chat_data.get('uploaded_files', []))
                if msg_count > 0 or file_count > 0:
                    info_text = f"   {msg_count} messages"
                    if file_count > 0:
                        info_text += f", {file_count} files"
                    st.caption(info_text)
        else:
            st.info("No chat sessions yet. Create a new chat to get started!")
        
        st.divider()
        
        # Content Sources Section (only show if a chat is selected)
        current_chat = get_current_chat()
        if current_chat:
            st.header(" Content Sources")
            st.caption(f"Content for: **{current_chat['name']}**")
            
            # PDF Upload
            st.subheader(" PDF Upload")
            uploaded_pdf = st.file_uploader(
                "Choose a PDF file",
                type="pdf",
                help="Upload a PDF file to extract and summarize content",
                key="pdf_uploader"
            )
            
            if uploaded_pdf is not None:
                if st.button(" Process PDF", use_container_width=True):
                    with st.spinner("Processing PDF..."):
                        try:
                            pdf_processor = PDFProcessor()
                            content = pdf_processor.extract_text(uploaded_pdf)
                            
                            # Add to current chat's content
                            current_chat["extracted_content"] = content
                            current_chat["uploaded_files"].append({
                                "name": uploaded_pdf.name,
                                "type": "PDF",
                                "content": content[:500] + "..." if len(content) > 500 else content,
                                "timestamp": datetime.now().isoformat()
                            })
                            
                            st.success(f" PDF processed! Extracted {len(content)} characters.")
                            st.rerun()
                        except Exception as e:
                            st.error(f" Error processing PDF: {str(e)}")
            
            # YouTube URL
            st.subheader(" YouTube Content")
            youtube_url = st.text_input(
                "YouTube URL",
                placeholder="https://www.youtube.com/watch?v=...",
                help="Enter a YouTube URL to extract content (transcript or metadata)",
                key="youtube_url"
            )
            
            if youtube_url:
                # Validate URL first
                youtube_extractor = YouTubeExtractor()
                validation = youtube_extractor.validate_url(youtube_url)
                
                if validation["valid"]:
                    # Show video info if available
                    if validation.get("video_info"):
                        video_info = validation["video_info"]
                        st.info(f" **{video_info['title']}** by {video_info['author']}")
                    
                    if st.button(" Extract YouTube Content", use_container_width=True):
                        with st.spinner("Extracting YouTube content..."):
                            try:
                                content = youtube_extractor.extract_transcript(youtube_url)
                                if content:
                                    # Determine content type
                                    content_type = "Transcript" if "Note:" not in content else "Metadata"
                                    
                                    # Add to current chat's content
                                    current_chat["extracted_content"] = content
                                    current_chat["uploaded_files"].append({
                                        "name": youtube_url,
                                        "type": f"YouTube ({content_type})",
                                        "content": content[:500] + "..." if len(content) > 500 else content,
                                        "timestamp": datetime.now().isoformat()
                                    })
                                    
                                    if "Note:" in content:
                                        st.warning(f" No transcript available. Extracted metadata: {len(content)} characters.")
                                        st.info(" You can still chat about the video using the title, description, and other metadata.")
                                    else:
                                        st.success(f" YouTube transcript extracted! {len(content)} characters.")
                                    
                                    st.rerun()
                                else:
                                    st.error(" No content found for this video.")
                            except Exception as e:
                                st.error(f" Error extracting YouTube content: {str(e)}")
                else:
                    st.error(f" Invalid YouTube URL: {validation.get('error', 'Unknown error')}")
            
            # Clear content for current chat
            if current_chat.get("extracted_content"):
                if st.button(" Clear Content", use_container_width=True):
                    current_chat["extracted_content"] = ""
                    current_chat["uploaded_files"] = []
                    st.success(" Content cleared for this chat!")
                    st.rerun()
            
            # Display uploaded files for current chat
            if current_chat.get("uploaded_files"):
                st.subheader(" Uploaded Content")
                for i, file in enumerate(current_chat["uploaded_files"]):
                    with st.expander(f" {file['type']}: {file['name'][:30]}..."):
                        st.text(file['content'])
                        st.caption(f"Uploaded: {file['timestamp']}")
        else:
            st.header(" Content Sources")
            st.info("Select a chat session to upload content.")

# Main chat interface
def render_chat_interface():
    current_chat = get_current_chat()
    
    if not current_chat:
        # Welcome screen
        st.markdown("""
        <div style=\"text-align: center; padding: 4rem 2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 20px; color: white; margin: 2rem 0;\">
            <h1 style=\"font-size: 3rem; margin-bottom: 1rem; color: #ffffff !important; -webkit-text-fill-color: #ffffff !important; background: none !important;\"> Welcome to AI Content Summarizer & Chat</h1>
            <p style=\"font-size: 1.2rem; margin-bottom: 2rem; color:#ffffff !important;\">Upload PDFs, extract YouTube content, and chat with AI to get summaries and insights!</p>
            <p style=\"font-size: 1rem; opacity: 0.9; color:#ffffff !important;\">Create a new chat session to get started.</p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Chat header
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.title(f" {current_chat['name']}")
    with col2:
        st.caption(f" {current_chat['created_at'][:10]}")
    with col3:
        st.caption(f" {len(current_chat['messages'])} messages")
    
    # Show content status
    if current_chat.get("extracted_content"):
        content_type = "Metadata" if "Note:" in current_chat["extracted_content"] else "Full Content"
        st.success(f" {content_type} loaded: {len(current_chat['extracted_content']):,} characters")
    
    # Chat messages
    chat_container = st.container()
    
    with chat_container:
        for message in current_chat['messages']:
            with st.chat_message(message["role"]):
                if message.get("type") == "quick_action":
                    # Special styling for quick action results
                    st.markdown(message["content"])
                else:
                    st.markdown(message["content"])
                if "timestamp" in message:
                    st.caption(message["timestamp"])
    
    # Chat input
    user_input = st.chat_input("Ask me anything about the uploaded content or start a general conversation...")
    
    if user_input:
        # Add user message to current chat
        user_message = {
            "role": "user",
            "content": user_input,
            "timestamp": datetime.now().strftime("%H:%M:%S")
        }
        save_chat_session(st.session_state.current_chat_id, user_message)
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(user_input)
            st.caption(user_message["timestamp"])
        
        # Generate AI response
        with st.chat_message("assistant"):
            with st.spinner(" Thinking..."):
                try:
                    # Get context from current chat's content
                    context = current_chat.get("extracted_content", "")
                    
                    # Generate response
                    response = st.session_state.chat_manager.generate_response(
                        user_input, 
                        context=context,
                        chat_history=current_chat['messages'][:-1]  # Exclude current message
                    )
                    
                    # Add AI response to current chat
                    ai_message = {
                        "role": "assistant",
                        "content": response,
                        "timestamp": datetime.now().strftime("%H:%M:%S")
                    }
                    save_chat_session(st.session_state.current_chat_id, ai_message)
                    
                    # Display AI response
                    st.markdown(response)
                    st.caption(ai_message["timestamp"])
                    
                except Exception as e:
                    error_msg = f"Sorry, I encountered an error: {str(e)}"
                    error_message = {
                        "role": "assistant",
                        "content": error_msg,
                        "timestamp": datetime.now().strftime("%H:%M:%S")
                    }
                    save_chat_session(st.session_state.current_chat_id, error_message)
                    st.error(error_msg)

# Quick actions panel
def render_quick_actions():
    current_chat = get_current_chat()
    
    if not current_chat:
        st.info("Select a chat session to use quick actions!")
        return
    
    if not current_chat.get("extracted_content"):
        st.info("Upload a PDF or enter a YouTube URL to get started!")
        return
    
    st.header(" Quick Actions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button(" Summarize Content", use_container_width=True):
            with st.spinner("Generating summary..."):
                try:
                    summary = st.session_state.gemini_client.summarize_text(current_chat["extracted_content"])
                    add_quick_action_to_chat(" Content Summary", summary)
                    st.success(" Summary added to chat!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error generating summary: {str(e)}")
        
        if st.button(" Extract Key Points", use_container_width=True):
            with st.spinner("Extracting key points..."):
                try:
                    key_points = st.session_state.gemini_client.extract_key_points(current_chat["extracted_content"])
                    formatted_points = "\n".join([f"{i}. {point}" for i, point in enumerate(key_points, 1)])
                    add_quick_action_to_chat(" Key Points", formatted_points)
                    st.success(" Key points added to chat!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error extracting key points: {str(e)}")
    
    with col2:
        if st.button(" Generate Questions", use_container_width=True):
            with st.spinner("Generating questions..."):
                try:
                    questions = st.session_state.gemini_client.generate_questions(current_chat["extracted_content"])
                    formatted_questions = "\n".join([f"{i}. {question}" for i, question in enumerate(questions, 1)])
                    add_quick_action_to_chat(" Generated Questions", formatted_questions)
                    st.success(" Questions added to chat!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error generating questions: {str(e)}")
        
        if st.button(" Analyze Sentiment", use_container_width=True):
            with st.spinner("Analyzing sentiment..."):
                try:
                    sentiment = st.session_state.gemini_client.analyze_sentiment(current_chat["extracted_content"])
                    add_quick_action_to_chat(" Sentiment Analysis", sentiment["analysis"])
                    st.success(" Sentiment analysis added to chat!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error analyzing sentiment: {str(e)}")

# Main app
def main():
    # Load CSS
    load_css()
    
    # Initialize session state
    init_session_state()
    
    # Initialize components
    init_components()
    
    # Render sidebar
    render_sidebar()
    
    # Main content area
    col1, col2 = st.columns([3, 1])
    
    with col1:
        render_chat_interface()
    
    with col2:
        render_quick_actions()
        
        # Statistics
        if st.session_state.chat_sessions:
            st.header(" Statistics")
            
            total_messages = sum(len(chat['messages']) for chat in st.session_state.chat_sessions.values())
            total_files = sum(len(chat.get('uploaded_files', [])) for chat in st.session_state.chat_sessions.values())
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total Messages", total_messages)
            with col2:
                st.metric("Active Chats", len(st.session_state.chat_sessions))
            
            st.metric("Total Files", total_files)
            
            # Show current chat info
            current_chat = get_current_chat()
            if current_chat and current_chat.get("extracted_content"):
                content_length = len(current_chat["extracted_content"])
                st.metric("Current Content", f"{content_length:,} chars")

if __name__ == "__main__":
    main()
