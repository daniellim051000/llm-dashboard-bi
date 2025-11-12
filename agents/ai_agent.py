"""
AI Agent powered by Azure OpenAI with function calling

This module handles:
- Azure OpenAI client configuration
- Chat completion with streaming
- Function calling orchestration
- Conversation management
"""
import json
import sys
from pathlib import Path
from typing import List, Dict, Any, Generator
from openai import AzureOpenAI

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from utils.config import config
from agents.prompts import SYSTEM_PROMPT
from agents.functions import FUNCTION_DEFINITIONS, execute_function


class AIAgent:
    """AI Business Intelligence Agent"""

    def __init__(self):
        """Initialize the AI agent with Azure OpenAI client"""
        self.client = AzureOpenAI(
            api_key=config.AZURE_OPENAI_API_KEY,
            api_version=config.AZURE_OPENAI_API_VERSION,
            azure_endpoint=config.AZURE_OPENAI_ENDPOINT
        )
        self.deployment_name = config.AZURE_OPENAI_DEPLOYMENT_NAME
        self.conversation_history = []
        self.system_prompt = SYSTEM_PROMPT

    def initialize_conversation(self):
        """Initialize a new conversation with system prompt"""
        self.conversation_history = [
            {"role": "system", "content": self.system_prompt}
        ]

    def add_user_message(self, message: str):
        """Add a user message to the conversation history"""
        self.conversation_history.append({
            "role": "user",
            "content": message
        })

    def add_assistant_message(self, message: str):
        """Add an assistant message to the conversation history"""
        self.conversation_history.append({
            "role": "assistant",
            "content": message
        })

    def chat(self, user_message: str, stream: bool = True) -> Generator[Dict[str, Any], None, None]:
        """
        Send a message and get a streaming response with function calling support

        Args:
            user_message: The user's message
            stream: Whether to stream the response

        Yields:
            Dictionary with response chunks and metadata
        """
        # Add user message to history
        self.add_user_message(user_message)

        # Initial API call
        response = self.client.chat.completions.create(
            model=self.deployment_name,
            messages=self.conversation_history,
            functions=FUNCTION_DEFINITIONS,
            function_call="auto",
            temperature=0.7,
            stream=stream
        )

        if stream:
            # Handle streaming response
            collected_messages = []
            function_name = None
            function_arguments = ""

            for chunk in response:
                if not chunk.choices:
                    continue

                delta = chunk.choices[0].delta

                # Check if function calling is triggered
                if delta.function_call:
                    # Function name
                    if delta.function_call.name:
                        function_name = delta.function_call.name
                        yield {
                            "type": "function_call_start",
                            "function_name": function_name
                        }

                    # Function arguments (streamed)
                    if delta.function_call.arguments:
                        function_arguments += delta.function_call.arguments

                # Regular content
                elif delta.content:
                    collected_messages.append(delta.content)
                    yield {
                        "type": "content",
                        "content": delta.content
                    }

                # Check if done
                if chunk.choices[0].finish_reason:
                    if chunk.choices[0].finish_reason == "function_call":
                        # Execute function
                        yield {"type": "function_call_executing"}

                        try:
                            arguments = json.loads(function_arguments)
                            result = execute_function(function_name, arguments)

                            yield {
                                "type": "function_call_complete",
                                "function_name": function_name,
                                "arguments": arguments,
                                "result": result
                            }

                            # Add function call and result to conversation
                            self.conversation_history.append({
                                "role": "assistant",
                                "content": None,
                                "function_call": {
                                    "name": function_name,
                                    "arguments": json.dumps(arguments)
                                }
                            })

                            self.conversation_history.append({
                                "role": "function",
                                "name": function_name,
                                "content": json.dumps(result)
                            })

                            # Make another API call to get the final response
                            follow_up_response = self.client.chat.completions.create(
                                model=self.deployment_name,
                                messages=self.conversation_history,
                                temperature=0.7,
                                stream=True
                            )

                            # Stream the follow-up response
                            final_message = []
                            for follow_chunk in follow_up_response:
                                if follow_chunk.choices and follow_chunk.choices[0].delta.content:
                                    content = follow_chunk.choices[0].delta.content
                                    final_message.append(content)
                                    yield {
                                        "type": "content",
                                        "content": content
                                    }

                            # Add final assistant message to history
                            self.add_assistant_message("".join(final_message))

                        except Exception as e:
                            yield {
                                "type": "error",
                                "error": f"Function execution error: {str(e)}"
                            }

                    elif chunk.choices[0].finish_reason == "stop":
                        # Normal completion
                        full_message = "".join(collected_messages)
                        if full_message:
                            self.add_assistant_message(full_message)
                        yield {"type": "done"}

        else:
            # Non-streaming response (simpler, for testing)
            choice = response.choices[0]

            if choice.finish_reason == "function_call":
                # Execute function
                function_call = choice.message.function_call
                function_name = function_call.name
                arguments = json.loads(function_call.arguments)

                result = execute_function(function_name, arguments)

                # Add to conversation
                self.conversation_history.append({
                    "role": "assistant",
                    "content": None,
                    "function_call": {
                        "name": function_name,
                        "arguments": json.dumps(arguments)
                    }
                })

                self.conversation_history.append({
                    "role": "function",
                    "name": function_name,
                    "content": json.dumps(result)
                })

                # Get final response
                follow_up = self.client.chat.completions.create(
                    model=self.deployment_name,
                    messages=self.conversation_history,
                    temperature=0.7
                )

                final_message = follow_up.choices[0].message.content
                self.add_assistant_message(final_message)

                yield {
                    "type": "complete",
                    "content": final_message,
                    "function_call": {
                        "name": function_name,
                        "arguments": arguments,
                        "result": result
                    }
                }
            else:
                # Regular response
                message = choice.message.content
                self.add_assistant_message(message)
                yield {
                    "type": "complete",
                    "content": message
                }

    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """Get the full conversation history"""
        return self.conversation_history

    def clear_conversation(self):
        """Clear conversation history and start fresh"""
        self.initialize_conversation()


# Create a singleton agent instance
agent = AIAgent()


if __name__ == "__main__":
    """Test the AI agent"""
    print("Testing AI Agent...\n")

    # Initialize
    agent.initialize_conversation()

    # Test query
    test_message = "What's a quick summary of our business metrics?"

    print(f"User: {test_message}\n")
    print("Assistant: ", end="", flush=True)

    for chunk in agent.chat(test_message, stream=True):
        if chunk["type"] == "content":
            print(chunk["content"], end="", flush=True)
        elif chunk["type"] == "function_call_start":
            print(f"\n[Calling function: {chunk['function_name']}]", flush=True)
        elif chunk["type"] == "function_call_complete":
            print(f"[Function complete: {chunk['function_name']}]\n", flush=True)
        elif chunk["type"] == "done":
            print("\n")
