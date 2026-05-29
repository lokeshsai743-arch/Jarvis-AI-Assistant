import webbrowser
import pyttsx3
import musicLibrary
import requests
from groq import Groq
import time
import speech_recognition as sr
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wavfile

# =========================
# API KEYS
# =========================

newsapi      = "your api key"

groq_api_key = "your api key"

# =========================
# GROQ CLIENT
# =========================

client = Groq(api_key=groq_api_key)

# =========================
# SPEECH RECOGNIZER
# =========================

recognizer = sr.Recognizer()

# =========================
# SPEAK FUNCTION
# =========================

def speak(text):

    print("Jarvis:", text)

    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)
    engine.setProperty('rate', 170)
    engine.say(text)
    engine.runAndWait()
    engine.stop()

    time.sleep(0.2)

# =========================
# LISTEN FUNCTION
# records using sounddevice (no PyAudio needed)
# sends WAV to Google Speech Recognition
# =========================

def listen():

    fs       = 16000   # sample rate
    duration = 8     # seconds to record

    print("Jarvis Listening.....")

    try:

        # record audio — sounddevice works on all Python versions, no PyAudio
        recording = sd.rec(
            int(duration * fs),
            samplerate = fs,
            channels   = 1,
            dtype      = np.int16
        )

        sd.wait()  # wait until recording finishes

        # save to wav file
        wavfile.write("input.wav", fs, recording)

        # pass wav file to Google Speech Recognition
        with sr.AudioFile("input.wav") as source:

            recognizer.adjust_for_ambient_noise(source, duration=0.3)
            audio = recognizer.record(source)

        text = recognizer.recognize_google(audio)

        print("You said:", text)

        return text.lower()

    except sr.UnknownValueError:

        print("Could not understand audio")
        return ""

    except sr.RequestError as e:

        print("Google API error:", e)
        return ""

    except Exception as e:

        print("Listen error:", e)
        return ""

# =========================
# AI FUNCTION
# =========================

def aiProcess(command):

    response = client.chat.completions.create(
        model    = "llama-3.3-70b-versatile",
        messages = [
            {"role": "system", "content": "You are Jarvis, a smart AI assistant. Give short helpful answers. Keep your answer under 3 sentences."},
            {"role": "user",   "content": command}
        ]
    )

    return response.choices[0].message.content

# =========================
# COMMAND PROCESSOR
# =========================

def processCommand(c):

    c = c.lower()

    print("Processing Command:", c)

    # =========================
    # OPEN WEBSITES
    # =========================

    if "google" in c:

        speak("Opening Google")
        webbrowser.open("https://google.com")

    elif "youtube" in c:

        speak("Opening YouTube")
        webbrowser.open("https://youtube.com")

    elif "facebook" in c:

        speak("Opening Facebook")
        webbrowser.open("https://facebook.com")

    elif "linkedin" in c:

        speak("Opening LinkedIn")
        webbrowser.open("https://linkedin.com")

    # =========================
    # PLAY MUSIC
    # =========================

    elif "play" in c:

        try:
            words = c.split()
            song  = " ".join(words[1:])
            link  = musicLibrary.music[song]
            speak(f"Playing {song}")
            webbrowser.open(link)

        except:
            speak("Song not found")

    # =========================
    # NEWS
    # =========================

    elif "news" in c:

        speak("Fetching latest news")

        r = requests.get(
            f"https://newsapi.org/v2/top-headlines?sources=bbc-news,cnn,the-hindu&apiKey={newsapi}"
        )

        if r.status_code == 200:

            data     = r.json()
            articles = data.get('articles', [])

            if len(articles) == 0:
                speak("No news found")

            else:
                speak(f"Here are the top {min(5, len(articles))} headlines")
                for article in articles[:5]:
                    print(article['title'])
                    speak(article['title'])

        else:
            speak("Unable to fetch news")
            print("News Error:", r.json())

    # =========================
    # TIME
    # =========================

    elif "time" in c:

        from datetime import datetime
        current_time = datetime.now().strftime("%I:%M %p")
        speak(f"The time is {current_time}")

    # =========================
    # EXIT
    # =========================

    elif "exit" in c or "stop" in c or "bye" in c:

        speak("Goodbye")
        exit()

    # =========================
    # AI CHAT
    # =========================

    else:

        speak("Thinking")

        try:

            output = aiProcess(c)
            print(output)
            speak(output)

        except Exception as e:

            print("Groq Error:", e)

            if "429" in str(e) or "rate_limit" in str(e).lower():
                speak("Sorry, I am receiving too many requests. Please try again in a moment.")

            elif "401" in str(e) or "invalid_api_key" in str(e).lower():
                speak("Sorry, there is a problem with my API key.")

            else:
                speak("Sorry, I could not process that. Please try again.")

# =========================
# MAIN PROGRAM
# =========================

if __name__ == "__main__":

    speak("Initiating Jarvis")

    while True:

        try:

            print("\nWaiting for wake word...")

            word = listen()

            print("Detected:", word)

            if "jarvis" in word.lower():

                speak("Yes")
                speak("How Can I Assist You...")
                time.sleep(0.2)

                print("\nJarvis Active — speak your command now...\n")

                command = listen()

                print("Command:", command)

                if command:
                    processCommand(command)

        except Exception as e:

            print("Main Error:", e)
