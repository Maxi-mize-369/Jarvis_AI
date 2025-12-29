from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import dotenv_values 
import os
import mtranslate as mt

env_vars = dotenv_values(".env")
InputLanguage = env_vars.get('InputLanguage')

HtmlCode = '''<!DOCTYPE html>
<html lang="en">
<head>
    <title>Speech Recognition</title>
</head>
<body>
    <button id="start" onclick="startRecognition()">Start Recognition</button>
    <button id="end" onclick="stopRecognition()">Stop Recognition</button>
    <p id="output"></p>
    <script>
        const output = document.getElementById('output');
        let recognition;

        function startRecognition() {
            recognition = new webkitSpeechRecognition() || new SpeechRecognition();
            recognition.lang = '';
            recognition.continuous = true;

            recognition.onresult = function(event) {
                const transcript = event.results[event.results.length - 1][0].transcript;
                output.textContent += transcript;
            };

            recognition.onend = function() {
                recognition.start();
            };
            recognition.start();
        }

        function stopRecognition() {
            recognition.stop();
            output.innerHTML = "";
        }
    </script>
</body>
</html>'''

HtmlCode = str(HtmlCode).replace("recognition.lang = '';",f"recognition.lang = '{InputLanguage}';")

with open(r"Data\Voice.html","w") as f:
    f.write(HtmlCode)

current_dir = os.getcwd()

Link = f"{current_dir}/Data/Voice.html"

chrome_options = Options()
user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/89.0.142.86 Safari/537.36"
chrome_options.add_argument(f'user-agent={user_agent}')
chrome_options.add_argument("--use-fake-ui-for-media-stream")
chrome_options.add_argument("--use-fake-device-for-media-stream")  
chrome_options.add_argument("--headless=new")

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)

TempDirPath = rf"{current_dir}/Frontend/Files"

def SetAssistanceStatus(Status):
    """Set the current status of the assistant"""
    try:
        # Ensure directory exists
        os.makedirs(TempDirPath, exist_ok=True)
        
        with open(rf'{TempDirPath}/Status.data', 'w', encoding='utf-8') as f:
            f.write(Status) 
    except Exception as e:
        print(f"Error setting status: {e}")

def QueryModifier(Query):
    """Modify the query for better processing"""
    try:
        new_query = Query.lower().strip()
        query_words = new_query.split()
        question_words = ["how","what","who","where","when","why","which","whose","whom","can you","what is"]

        if any(word + " " in new_query for word in question_words):
            if query_words[-1][-1] in ['.','?','!']:
                new_query = new_query[:-1]+'?'
            else:
                new_query += '?'
        else:
            if query_words[-1][-1] in ['.','?','!']:
                new_query = new_query[:-1]+'.'
            else:
                new_query += '.'
        return new_query.capitalize()
    except Exception as e:
        print(f"Error modifying query: {e}")
        return Query

def UniversalTranslator(Text):
    """Translate text to English"""
    try:
        english_translation = mt.translate(Text, "en", "auto")
        return english_translation.capitalize()
    except Exception as e:
        print(f"Translation error: {e}")
        return Text

def SpeechRecognition():
    """Handle speech recognition"""
    try:
        driver.get("file:///" + Link)
        driver.find_element(by=By.ID, value="start").click()

        while True:
            try:
                Text = driver.find_element(by=By.ID, value="output").text

                if Text:
                    driver.find_element(by=By.ID, value="end").click()

                    if InputLanguage.lower() == 'en' or 'en' in InputLanguage.lower():
                        return QueryModifier(Text)
                    else:
                        SetAssistanceStatus("Translating...")
                        return QueryModifier(UniversalTranslator(Text))
            except Exception as e:
                # Continue listening if element not found yet
                time.sleep(0.1)
                
    except Exception as e:
        print(f"Speech recognition error: {e}")
        return None
    finally:
        # Clean up
        try:
            driver.find_element(by=By.ID, value="end").click()
        except:
            pass

if __name__ == "__main__":
    import time
    while True:
        Text = SpeechRecognition()
        if Text:
            print(Text)
        time.sleep(1)