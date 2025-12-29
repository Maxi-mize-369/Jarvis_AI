# voice_assistant.py
import os
import sys
import json
import requests
import threading
import time
from dotenv import dotenv_values

# Add the backend directory to the path to import your modules
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

# Import your existing modules
from SpeechToText import SpeechRecognition, SetAssistanceStatus
from TextToSpeech import TextToSpeech

# Load environment variables
env_vars = dotenv_values(".env")
GROQ_API_KEY = env_vars.get("GROQ_API_KEY")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

class VoiceAssistant:
    def __init__(self):
        self.is_running = False
        self.conversation_history = []
        self.stop_playback = False
        
    def call_groq_api(self, user_input):
        """Call Groq API to get AI response"""
        try:
            headers = {
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            }
            
            # Prepare conversation history for context
            messages = [
                {
                    "role": "system", 
                    "content": "You are a helpful and friendly voice assistant. Keep responses concise and natural for speech (under 2-3 sentences when possible)."
                }
            ]
            
            # Add conversation history (last 5 exchanges)
            for user_msg, assistant_msg in self.conversation_history[-5:]:
                messages.extend([
                    {"role": "user", "content": user_msg},
                    {"role": "assistant", "content": assistant_msg}
                ])
            
            # Add current user input
            messages.append({"role": "user", "content": user_input})
            
            payload = {
                "messages": messages,
                "model": "llama-3.1-8b-instant",  # You can change this to other Groq models
                "temperature": 0.7,
                "max_tokens": 150,
                "top_p": 1,
                "stream": False
            }
            
            response = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            assistant_response = result["choices"][0]["message"]["content"]
            
            # Update conversation history
            self.conversation_history.append((user_input, assistant_response))
            
            return assistant_response
            
        except requests.exceptions.RequestException as e:
            print(f"API request error: {e}")
            return "I'm having trouble connecting right now. Please try again."
        except Exception as e:
            print(f"Error processing API response: {e}")
            return "I encountered an error while processing your request."
    
    def playback_control(self, user_input=None):
        """Control playback based on user input"""
        if user_input is not None:
            # Check if user wants to stop
            stop_commands = ["stop", "cancel", "enough", "quit", "exit"]
            if any(cmd in user_input.lower() for cmd in stop_commands):
                self.stop_playback = True
                return False
        return True
    
    def process_voice_input(self):
        """Main processing loop for voice input"""
        try:
            SetAssistanceStatus("Listening...")
            print("🎤 Listening for voice input...")
            
            # Get voice input
            user_text = SpeechRecognition()
            
            if user_text and user_text.strip():
                print(f"🗣️ You said: {user_text}")
                
                # Update status
                SetAssistanceStatus("Processing...")
                print("🤔 Processing with Groq API...")
                
                # Get AI response
                ai_response = self.call_groq_api(user_text)
                print(f"🤖 Assistant: {ai_response}")
                
                # Update status
                SetAssistanceStatus("Speaking...")
                print("🔊 Converting to speech...")
                
                # Reset playback control
                self.stop_playback = False
                
                # Convert to speech
                TextToSpeech(ai_response, self.playback_control)
                
                # Update status
                SetAssistanceStatus("Ready")
                print("✅ Ready for next input")
                
                return True
            else:
                print("❌ No speech detected")
                SetAssistanceStatus("Ready")
                return False
                
        except Exception as e:
            print(f"❌ Error in process_voice_input: {e}")
            SetAssistanceStatus("Error")
            return False
    
    def run_continuous(self):
        """Run the voice assistant in continuous mode"""
        self.is_running = True
        print("🚀 Voice Assistant Started!")
        print("💡 Say 'stop', 'quit', or 'exit' to end the conversation")
        print("🔇 Say 'stop' during speech to interrupt playback")
        print("-" * 50)
        
        SetAssistanceStatus("Ready")
        
        try:
            while self.is_running:
                success = self.process_voice_input()
                
                if not success:
                    # Brief pause before retrying if there was an error
                    time.sleep(2)
                    
        except KeyboardInterrupt:
            print("\n🛑 Shutting down voice assistant...")
        finally:
            self.is_running = False
            SetAssistanceStatus("Offline")
            print("👋 Voice Assistant stopped")
    
    def run_single(self):
        """Run a single voice interaction"""
        print("🎤 Starting single voice interaction...")
        return self.process_voice_input()

def main():
    assistant = VoiceAssistant()
    
    print("Voice Assistant - Choose mode:")
    print("1. Continuous mode (keep listening)")
    print("2. Single interaction mode")
    print("3. Test mode (text input)")
    
    try:
        choice = input("Enter choice (1/2/3): ").strip()
        
        if choice == "1":
            assistant.run_continuous()
        elif choice == "2":
            assistant.run_single()
        elif choice == "3":
            # Test mode with text input
            while True:
                user_input = input("\nYou: ").strip()
                if user_input.lower() in ['quit', 'exit', 'stop']:
                    break
                response = assistant.call_groq_api(user_input)
                print(f"Assistant: {response}")
        else:
            print("Invalid choice. Starting in continuous mode...")
            assistant.run_continuous()
            
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")

if __name__ == "__main__":
    main()