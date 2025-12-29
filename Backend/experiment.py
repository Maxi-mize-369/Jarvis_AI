import os
import json
import logging
import requests
import time
import mtranslate as mt
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import dotenv_values

# Configure logging - suppress Selenium debug logs but keep our logs
logging.basicConfig(level=logging.INFO)
logging.getLogger('selenium').setLevel(logging.WARNING)
logging.getLogger('urllib3').setLevel(logging.WARNING)

# Load environment variables
env_vars = dotenv_values(".env")
InputLanguage = env_vars.get('InputLanguage', 'en-US')
OLLAMA_API_URL = env_vars.get('OLLAMA_API_URL', "http://localhost:11434/api/generate")
MODEL_NAME = env_vars.get('MODEL_NAME', "mistral")

class VoiceToLLMAssistant:
    def __init__(self):
        self.driver = self._setup_selenium()
        self.voice_link = self._create_voice_html()
        
    def _create_voice_html(self):
        """Create HTML file for speech recognition"""
        current_dir = os.getcwd()
        voice_html_path = os.path.join(current_dir, "Data", "Voice.html")
        os.makedirs(os.path.dirname(voice_html_path), exist_ok=True)
        
        html_content = f'''<!DOCTYPE html>
        <html lang="en">
        <head>
            <title>Speech Recognition</title>
        </head>
        <body>
            <button id="start">Start Recognition</button>
            <button id="end">Stop Recognition</button>
            <p id="output"></p>
            <script>
                const output = document.getElementById('output');
                let recognition;

                document.getElementById('start').addEventListener('click', () => {{
                    recognition = new webkitSpeechRecognition() || new SpeechRecognition();
                    recognition.lang = '{InputLanguage}';
                    recognition.continuous = true;

                    recognition.onresult = function(event) {{
                        const transcript = event.results[event.results.length - 1][0].transcript;
                        output.textContent = transcript;  // Replace instead of append
                    }};

                    recognition.start();
                }});

                document.getElementById('end').addEventListener('click', () => {{
                    if (recognition) {{
                        recognition.stop();
                        output.textContent = "";
                    }}
                }});
            </script>
        </body>
        </html>'''
        
        with open(voice_html_path, "w") as f:
            f.write(html_content)
            
        return f"file:///{voice_html_path}"

    def _setup_selenium(self):
        """Configure and return Chrome WebDriver"""
        chrome_options = Options()
        chrome_options.add_argument("--use-fake-ui-for-media-stream")
        chrome_options.add_argument("--use-fake-device-for-media-stream")  
        chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--log-level=3")  # Suppress ChromeDriver logs
        
        service = Service(
            ChromeDriverManager().install(),
            service_args=['--verbose'],  # Optional: for debugging if needed
            log_path=os.devnull  # Discard chromedriver logs
        )
        
        return webdriver.Chrome(service=service, options=chrome_options)

    def __del__(self):
        """Cleanup when instance is destroyed"""
        if hasattr(self, 'driver'):
            self.driver.quit()

    @staticmethod
    def query_modifier(query):
        """Modify the query for better processing"""
        if not query:
            return query
            
        query = query.strip().capitalize()
        question_words = ["how", "what", "who", "where", "when", "why", "which", "whose", "whom"]
        
        # Check if it's a question
        is_question = any(query.lower().startswith(word) for word in question_words)
        
        # Ensure proper punctuation
        if query[-1] not in ['.', '?', '!']:
            return query + ('?' if is_question else '.')
        return query

    @staticmethod
    def universal_translator(text):
        """Translate text to English if needed"""
        if not text:
            return text
            
        try:
            if InputLanguage.lower().startswith('en'):
                return text.capitalize()
            return mt.translate(text, "en", "auto").capitalize()
        except Exception as e:
            logging.error(f"Translation error: {e}")
            return text

    def speech_recognition(self):
        """Handle speech recognition with timeout"""
        try:
            self.driver.get(self.voice_link)
            start_button = self.driver.find_element(By.ID, "start")
            end_button = self.driver.find_element(By.ID, "end")
            output_element = self.driver.find_element(By.ID, "output")
            
            start_button.click()
            logging.info("Listening... (Speak now)")
            
            # Wait for speech input with timeout
            start_time = time.time()
            while time.time() - start_time < 10:  # 10 second timeout
                text = output_element.text
                if text:
                    end_button.click()
                    return self.query_modifier(self.universal_translator(text))
                time.sleep(0.1)
                
            end_button.click()
            return None
            
        except Exception as e:
            logging.error(f"Speech recognition error: {e}")
            return None

    def ask_llm(self, prompt):
        """Send prompt to LLM and stream response"""
        if not prompt:
            return ""
            
        payload = {
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": True
        }

        try:
            response = requests.post(OLLAMA_API_URL, json=payload, stream=True)
            full_response = ""
            
            print("\nAssistant:", end=" ", flush=True)
            for line in response.iter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        if "response" in data:
                            full_response += data["response"]
                            print(data["response"], end="", flush=True)
                        if data.get("done", False):
                            break
                    except json.JSONDecodeError:
                        continue
            print("\n")
            return full_response
            
        except Exception as e:
            logging.error(f"LLM communication error: {e}")
            return f"Error: {str(e)}"

def main():
    assistant = VoiceToLLMAssistant()
    
    print("Voice-to-LLM Assistant")
    print("Press Ctrl+C to exit\n")
    
    try:
        while True:
            input("Press Enter to start speaking...")
            
            user_input = assistant.speech_recognition()
            if user_input:
                print(f"You: {user_input}")
                assistant.ask_llm(user_input)
                
    except KeyboardInterrupt:
        print("\nExiting...")
    finally:
        del assistant  # Ensure cleanup

if __name__ == "__main__":
    main()