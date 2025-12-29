from AppOpener import close, open as appopen
from webbrowser import open as webopen
from pywhatkit import search, playonyt
from dotenv import dotenv_values
from bs4 import BeautifulSoup
from rich import print
from groq import Groq
import webbrowser
import subprocess
import requests
import keyboard
import asyncio
import os

env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIKey")

classes = ['zCubwf', "hgKElc", "LTKOO sY7ric" "ZOLcw", "gsrt vk_bk FzvWSb YwPhnf", "pclqee", "tw-Data-text tw-text-small tw-ta",
"IZ6rdc", "O5uR6d LTKOO", "vlzY6d", "webanswers-webanswers_table_webanswers-table", "“dDoNo ikb4Bb gsrt", "sXLaQe",
"LwkfKe", "VQF4g", "qv3Wpe", "kno-rdesc", "SPZz6b"]

useragent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, Like Gecko) Chrome/100.0.4896.75 Safari/537.36"

client = Groq(api_key=GroqAPIKey)

professional_responses = [
    "Your satisfaction is my top priority; feel free to reach out if there's anything else I can help with.",
    "I'm at your service for any additional questions or support you may need - don't hesitate to ask"
]

messages = []
SystemChatBot = [{'role':'system','content':f"Hello, I am {os.environ.get('Username', 'User')}, You're a professional content writer. You have to write high-quality content like letters, applications, reports, and other documents based on the user's request."}]

def GoogleSearch(Topic):
    """Perform a Google search"""
    search(Topic)
    return True

def Content(Topic):
    """Generate content and open it in Notepad"""
    def OpenNotepad(File):
        """Open a file in Notepad"""
        try:
            # Try to open with default text editor
            if os.name == 'nt':  # Windows
                os.startfile(File)
            else:  # Mac/Linux
                subprocess.call(('open', File))
            return True
        except:
            try:
                # Fallback to notepad.exe on Windows
                if os.name == 'nt':
                    subprocess.Popen(['notepad.exe', File])
                    return True
            except Exception as e:
                print(f"Error opening file: {e}")
                return False

    def ContentWriter(prompt):
        """Generate content using Groq API"""
        try:
            messages.append({'role':'user','content':f"{prompt}"})
            completion = client.chat.completions.create(
            model="llama3-70b-8192",  # Updated model name
            messages=SystemChatBot + messages,
            max_tokens=2048,
            temperature=0.7,
            top_p=1,
            stream=True,
            stop=None
            )

            Answer = ""
            for chunk in completion:
                if chunk.choices[0].delta.content:
                    Answer += chunk.choices[0].delta.content

            Answer = Answer.replace("</s>","")
            messages.append({'role':'assistant','content':Answer})
            return Answer
        except Exception as e:
            print(f"Content generation error: {e}")
            return f"Error generating content: {e}"

    try:
        # Clean and prepare the topic
        Topic = Topic.replace("Content ", "").strip()
        if not Topic:
            return False

        # Generate content
        ContentByAI = ContentWriter(Topic)
        if not ContentByAI:
            return False

        # Prepare filename
        filename = Topic.lower().replace(' ','_')[:50]  # Limit filename length
        if not filename.endswith('.txt'):
            filename += '.txt'

        # Ensure Data directory exists
        os.makedirs("Data", exist_ok=True)

        # Write content to file
        filepath = os.path.join("Data", filename)
        with open(filepath, "w", encoding='utf-8') as f:
            f.write(ContentByAI)

        # Open in Notepad
        if OpenNotepad(filepath):
            return f"Content generated successfully and opened in Notepad: {filepath}"
        return "Content generated but could not open in Notepad"

    except Exception as e:
        print(f"Content generation error: {e}")
        return False

def YouTubeSearch(Topic):
    Url4Search = f"https://www.youtube.com/results?search_query={Topic}"
    webbrowser.open(Url4Search)
    return True

def PlayYoutube(query):
    playonyt(query)
    return True

def openApp(app,sess=requests.session()):
    try:
        appopen(app,match_closest=True,output=True,throw_error=True)
        return True
    except:
        def extract_link(html):
            if html is None:
                return []
            soup = BeautifulSoup(html,'html.parser')
            links = soup.find_all('a',{'jsname':'UWckNb'})
            return [link.get('href') for link in links]
        
        def search_google(query):
            url = f"https://www.google.com/search?q={query}"
            headers = {'User-Agent':useragent}
            response = sess.get(url,headers=headers)

            if response.status_code == 200:
                return response.text
            else :
                print("Failed to retrieve search results.")
            return None
        html = search_google(app)
        if html:
            link = extract_link(html)[0]
            webopen(link)

def CloseApp(app):
    if 'chrome' in app:
        pass
    else:
        try:
            close(app,match_closest=True,output=True,throw_error=True)
            return True
        except:
            return False
        
def System(command):
    def mute():
        keyboard.press_and_release("volume mute")
    def unmute():
        keyboard.press_and_release("volume unmute")
    def volume_up():
        keyboard.press_and_release("volume up")
    def volume_down():
        keyboard.press_and_release("volume down")

    if command == "mute":
        mute()
    elif command == "unmute":
        unmute()
    elif command == "volume up":
        volume_up()
    elif command == "volume down":
        volume_down()
    
    return True

async def TranslateAndExecute(commands: list[str]):

    funcs = []

    for command in commands:

        if command.startswith("open "):
            if "open it" in command:
                pass
            if "open file" == command:
                pass
            else:
                fun=asyncio.to_thread(openApp,command.removeprefix("open "))
                funcs.append(fun)
        elif command.startswith("general "):
            pass
        elif command.startswith("realtime "):
            pass
        elif command.startswith("close "):
            fun = asyncio.to_thread(CloseApp,command.removeprefix("close "))
            funcs.append(fun)
        elif command.startswith("play "):
            fun = asyncio.to_thread(PlayYoutube,command.removeprefix("play "))
            funcs.append(fun)
        elif command.startswith("content "):
            fun = asyncio.to_thread(Content,command.removeprefix("content "))
            funcs.append(fun)
        elif command.startswith("google search "):
            fun = asyncio.to_thread(GoogleSearch,command.removeprefix("google search "))
            funcs.append(fun)
        elif command.startswith("youtube search "):
            fun = asyncio.to_thread(YouTubeSearch,command.removeprefix("youtube search "))
            funcs.append(fun)
        elif command.startswith("system "):
            fun = asyncio.to_thread(System,command.removeprefix("system "))
            funcs.append(fun)
        else:
            print(f"No Function Found . For {command}")

    results = await asyncio.gather(*funcs)

    for result in results:
        if isinstance(result,str):
            yield result
        else:
            yield result

async def Automation(commands:list[str]):
    async for result in TranslateAndExecute(commands):
        pass
    return True

