"""
Chat interface component for the AI Business Intelligence Assistant

Provides:
- Chat message display
- Streaming responses
- Function call visibility
- Pre-loaded demo questions
"""
import streamlit as st
import json
import sys
from pathlib import Path
from typing import List, Dict

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from agents.ai_agent import agent


# Demo questions for easy testing
DEMO_QUESTIONS = [
    "📈 How did Q3 2024 sales compare to Q3 2023?",
    "👥 Show me our top 5 customers by revenue",
    "⚠️ Which customers are at risk based on recent support tickets?",
    "💰 What's the revenue breakdown by region for 2024?",
    "📦 How are our different product categories performing?",
    "🎯 What's our average deal size and how many deals did we close this year?",
    "🌐 What are the current trends in cloud computing and SaaS?",
    "🔧 How many open support tickets do we have and what are the critical ones?",
]


def initialize_chat():
    """Initialize chat session state"""
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "agent_initialized" not in st.session_state:
        agent.initialize_conversation()
        st.session_state.agent_initialized = True


def display_message(role: str, content: str, metadata: Dict = None):
    """
    Display a chat message

    Args:
        role: 'user' or 'assistant'
        content: Message content
        metadata: Optional metadata (function calls, etc.)
    """
    with st.chat_message(role):
        st.markdown(content)

        # Display metadata if available
        if metadata:
            if "function_call" in metadata:
                with st.expander("🔧 Function Call Details"):
                    st.json(metadata["function_call"])


def display_function_call(function_name: str, arguments: Dict, result: Dict):
    """Display function call information in an expander"""
    with st.status(f"Executed: {function_name}", state="complete"):
        col1, col2 = st.columns(2)

        with col1:
            st.write("**Arguments:**")
            st.json(arguments)

        with col2:
            st.write("**Result:**")
            if result.get("success"):
                if "data" in result:
                    st.write(f"✓ Retrieved {len(result['data'])} rows")
                    if result.get("truncated"):
                        st.info("Results truncated to 100 rows")
                elif "results" in result:
                    st.write(f"✓ Found {len(result['results'])} search results")
                elif "metrics" in result:
                    st.write("✓ Retrieved summary metrics")
            else:
                st.error(f"Error: {result.get('error', 'Unknown error')}")


def handle_user_input(user_message: str):
    """
    Handle user input and get AI response

    Args:
        user_message: The user's message
    """
    # Display user message
    st.session_state.messages.append({"role": "user", "content": user_message})
    display_message("user", user_message)

    # Get AI response with streaming
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""
        function_calls = []

        try:
            for chunk in agent.chat(user_message, stream=True):
                if chunk["type"] == "content":
                    full_response += chunk["content"]
                    response_placeholder.markdown(full_response + "▌")

                elif chunk["type"] == "function_call_start":
                    with st.status(f"Calling function: {chunk['function_name']}...", expanded=True) as status:
                        st.write(f"Analyzing your request...")

                elif chunk["type"] == "function_call_complete":
                    # Display function call details
                    display_function_call(
                        chunk["function_name"],
                        chunk["arguments"],
                        chunk["result"]
                    )
                    function_calls.append({
                        "name": chunk["function_name"],
                        "arguments": chunk["arguments"],
                        "result": chunk["result"]
                    })

                elif chunk["type"] == "error":
                    st.error(chunk["error"])

                elif chunk["type"] == "done":
                    # Remove cursor
                    response_placeholder.markdown(full_response)

            # Save assistant message
            message_data = {"role": "assistant", "content": full_response}
            if function_calls:
                message_data["metadata"] = {"function_calls": function_calls}

            st.session_state.messages.append(message_data)

        except Exception as e:
            st.error(f"Error: {str(e)}")
            st.exception(e)


def render_demo_questions():
    """Render demo questions as buttons"""
    st.sidebar.markdown("### 💡 Try These Questions")
    st.sidebar.markdown("Click any question to ask the AI:")

    for question in DEMO_QUESTIONS:
        # Remove emoji for button label
        question_text = question.split(" ", 1)[1] if " " in question else question
        if st.sidebar.button(question_text, key=f"demo_{question}", use_container_width=True):
            return question_text

    return None


def render_chat_interface():
    """Render the complete chat interface"""
    st.title("💬 AI Business Intelligence Assistant")
    st.markdown("Ask questions about your business data and get intelligent insights!")

    # Initialize chat
    initialize_chat()

    # Sidebar with demo questions
    demo_question = render_demo_questions()

    # Display conversation history
    for message in st.session_state.messages:
        role = message["role"]
        content = message["content"]
        metadata = message.get("metadata")

        display_message(role, content, metadata)

    # Chat input
    user_input = st.chat_input("Ask a question about your business...")

    # Handle demo question click
    if demo_question:
        handle_user_input(demo_question)
        st.rerun()

    # Handle user input
    if user_input:
        handle_user_input(user_input)
        st.rerun()

    # Sidebar controls
    st.sidebar.markdown("---")

    col1, col2 = st.sidebar.columns(2)

    with col1:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            agent.clear_conversation()
            st.rerun()

    with col2:
        if st.button("📋 Export", use_container_width=True):
            # Export conversation as JSON
            export_data = {
                "conversation": st.session_state.messages,
                "timestamp": st.session_state.get("chat_start_time", "unknown")
            }
            st.sidebar.download_button(
                label="Download JSON",
                data=json.dumps(export_data, indent=2),
                file_name="conversation.json",
                mime="application/json"
            )

    # Info section
    st.sidebar.markdown("---")
    st.sidebar.markdown("### ℹ️ About")
    st.sidebar.info(
        "This AI assistant can:\n\n"
        "• Query your business database\n"
        "• Compare metrics across time periods\n"
        "• Identify trends and patterns\n"
        "• Search for market insights\n"
        "• Provide data-driven recommendations"
    )


if __name__ == "__main__":
    """Test the chat interface"""
    st.set_page_config(page_title="AI Chat", layout="wide")
    render_chat_interface()
