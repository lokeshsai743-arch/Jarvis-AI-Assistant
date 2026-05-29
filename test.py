import sounddevice as sd
from scipy.io.wavfile import write
import speech_recognition as sr
import numpy as np

recognizer = sr.Recognizer()

def listen():

    fs = 16000
    duration = 8

    print("Speak now...")

    recording = sd.rec(
        int(duration * fs),
        samplerate=fs,
        channels=1,
        dtype=np.int16
    )

    sd.wait()

    write("test.wav", fs, recording)

    print("Audio recorded")

    try:

        with sr.AudioFile("test.wav") as source:

            recognizer.adjust_for_ambient_noise(source)

            audio = recognizer.record(source)

        text = recognizer.recognize_google(audio)

        print("You said:", text)

    except sr.UnknownValueError:

        print("Google could not understand audio")

    except sr.RequestError as e:

        print("Google API error:", e)

    except Exception as e:

        print("Other error:", e)

listen()