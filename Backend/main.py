import asyncio
import os
import random
import time
from dotenv import dotenv_values
from rich import print
import threading
import pygame
import os
from Automation import Content  
from Automation import Automation
from Chatbot import ChatBot
from Model import FirstLayerDMM
from RealtimeSearchEngine import RealtimeSearchEngine
from SpeechToText import SpeechRecognition, SetAssistanceStatus
from TextToSpeech import TextToSpeech

# Load environment variables
env_vars = dotenv_values(".env")
Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")

# Initialize pygame mixer for audio
pygame.mixer.init()

# Global flag for controlling speech
speech_active = True

def stop_speech():
    """Stop any ongoing speech"""
    global speech_active
    speech_active = False
    pygame.mixer.music.stop()
    pygame.mixer.quit()
    speech_active = True

def process_query(query):
    """Process the user query through the decision model and execute appropriate actions"""
    if not query or not query.strip():
        return True
    
    try:
        # First pass through the decision model
        commands = FirstLayerDMM(query)
        
        # Check for exit command
        if any(cmd == "exit" for cmd in commands):
            return False
        
        # Process each command
        for command in commands:
            if command.startswith("content "):
                # Handle content generation specially
                result = Content(command.replace("content ", ""))
                if result:
                    print(f"[bold green]{Assistantname}:[/bold green] {result}")
                    if speech_active:
                        TextToSpeech("I've generated the content and opened it in Notepad for you.")
                else:
                    print(f"[bold red]Error:[/bold red] Could not generate content")
                    if speech_active:
                        TextToSpeech("Sorry, I couldn't generate that content.")
            elif command.startswith("general "):
                response = ChatBot(command.replace("general ", ""))
                print(f"[bold green]{Assistantname}:[/bold green] {response}")
                if speech_active:
                    TextToSpeech(response)
            elif command.startswith("realtime "):
                response = RealtimeSearchEngine(command.replace("realtime ", ""))
                print(f"[bold green]{Assistantname}:[/bold green] {response}")
                if speech_active:
                    TextToSpeech(response)
            else:
                # Handle other automation commands
                try:
                    asyncio.run(Automation([command]))
                except Exception as e:
                    print(f"[bold red]Automation Error:[/bold red] {str(e)}")
        
        return True
    
    except Exception as e:
        print(f"[bold red]Processing Error:[/bold red] {str(e)}")
        return True

def voice_input_loop():
    """Handle voice input in a separate thread"""
    while True:
        try:
            SetAssistanceStatus("Listening...")
            query = SpeechRecognition()
            if query:
                print(f"[bold blue]{Username}:[/bold blue] {query}")
                SetAssistanceStatus("Processing...")
                if not process_query(query):
                    break
        except Exception as e:
            print(f"[bold red]Voice Input Error:[/bold red] {str(e)}")
            time.sleep(1)

def text_input_loop():
    """Handle text input in the main thread"""
    while True:
        try:
            query = input(f"{Username}: ")
            if query.lower() in ['exit', 'quit', 'bye']:
                break
            if not process_query(query):
                break
        except Exception as e:
            print(f"[bold red]Text Input Error:[/bold red] {str(e)}")
            time.sleep(1)

def main():
    """Main function to run the AI assistant"""
    print(f"[bold magenta]Starting {Assistantname} AI Assistant...[/bold magenta]")
    print(f"[bold cyan]Hello {Username}! How can I assist you today?[/bold cyan]")
    
    # Start voice input in a separate thread
    voice_thread = threading.Thread(target=voice_input_loop, daemon=True)
    voice_thread.start()
    
    # Run text input in the main thread
    text_input_loop()
    
    print(f"[bold magenta]Goodbye {Username}! {Assistantname} signing off...[/bold magenta]")

if __name__ == "__main__":
    try:
        # Create Data directory if it doesn't exist
        if not os.path.exists("Data"):
            os.makedirs("Data")
        
        main()
    except KeyboardInterrupt:
        print("\n[bold magenta]Assistant shut down by user[/bold magenta]")
    finally:
        stop_speech()