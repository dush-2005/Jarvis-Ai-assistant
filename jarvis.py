import speech_recognition as sr
import pyttsx3
import datetime
import webbrowser
import wikipedia
import pywhatkit
import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# -------------------- TEXT TO SPEECH --------------------
engine = pyttsx3.init("sapi5")

voices = engine.getProperty("voices")
if len(voices) > 1:
    engine.setProperty("voice", voices[1].id)  # Female voice
else:
    engine.setProperty("voice", voices[0].id)

engine.setProperty("rate", 175)


def speak(audio):
    print(f"Jarvis: {audio}")
    engine.say(audio)
    engine.runAndWait()


# -------------------- TAKE COMMAND --------------------
def take_command():
    r = sr.Recognizer()

    with sr.Microphone() as source:
        print("🎤 Listening...")
        r.pause_threshold = 1
        r.adjust_for_ambient_noise(source, duration=1)

        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=7)
        except sr.WaitTimeoutError:
            return ""

    try:
        print("🧠 Recognizing...")
        query = r.recognize_google(audio, language="en-IN")
        print(f"User: {query}\n")
        return query.lower()

    except sr.UnknownValueError:
        return ""

    except sr.RequestError:
        speak("Internet connection problem.")
        return ""


# -------------------- HOTWORD DETECTION --------------------
def hotword_detect():
    r = sr.Recognizer()

    with sr.Microphone() as source:
        print("⚡ Say 'Hey Jarvis'...")
        r.adjust_for_ambient_noise(source, duration=1)

        try:
            audio = r.listen(source, timeout=10, phrase_time_limit=3)
            word = r.recognize_google(audio).lower()
            print("Heard:", word)
            return "hey jarvis" in word or "jarvis" in word

        except:
            return False


# -------------------- WEATHER --------------------
def get_weather(city):
    api_key = os.getenv("WEATHER_API")

    if not api_key:
        speak("Weather API key is missing.")
        return

    url = (
        f"https://api.openweathermap.org/data/2.5/weather?q={city}"
        f"&appid={api_key}&units=metric"
    )

    try:
        response = requests.get(url, timeout=10)
        data = response.json()

        if str(data.get("cod")) != "200":
            speak(f"Sorry, I could not find weather details for {city}.")
            return

        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]

        speak(f"The weather in {city} is {desc} with {temp} degree Celsius.")

    except Exception:
        speak("Unable to fetch weather information right now.")


# -------------------- GREETING --------------------
def greet_me():
    hour = datetime.datetime.now().hour

    if 0 <= hour < 12:
        speak("Good morning sir.")
    elif 12 <= hour < 18:
        speak("Good afternoon sir.")
    else:
        speak("Good evening sir.")

    speak("I am Jarvis. How can I assist you?")


# -------------------- MAIN JARVIS --------------------
def jarvis():
    greet_me()

    while True:
        query = take_command()

        if query == "":
            continue

        # EXIT
        if "stop" in query or "exit" in query or "bye" in query:
            speak("Goodbye sir.")
            break

        # OPEN WEBSITES
        elif "open youtube" in query:
            speak("Opening YouTube.")
            webbrowser.open("https://youtube.com")

        elif "open google" in query:
            speak("Opening Google.")
            webbrowser.open("https://google.com")

        elif "open instagram" in query:
            speak("Opening Instagram.")
            webbrowser.open("https://instagram.com")

        elif "open linkedin" in query:
            speak("Opening LinkedIn.")
            webbrowser.open("https://linkedin.com")

        # WIKIPEDIA
        elif "wikipedia" in query:
            speak("Searching Wikipedia.")

            topic = query.replace("wikipedia", "").strip()

            try:
                result = wikipedia.summary(topic, sentences=2)
                speak("According to Wikipedia.")
                speak(result)

            except wikipedia.exceptions.DisambiguationError:
                speak("Your query is ambiguous. Please be more specific.")

            except wikipedia.exceptions.PageError:
                speak("I could not find anything on Wikipedia.")

            except Exception:
                speak("Wikipedia is not responding right now.")

        # PLAY SONG
        elif query.startswith("play "):
            song = query.replace("play", "", 1).strip()

            if song:
                speak(f"Playing {song}")
                pywhatkit.playonyt(song)

        # TIME
        elif (
            "time" in query
            or "current time" in query
            or "tell me time" in query
        ):
            now = datetime.datetime.now().strftime("%I:%M %p")
            speak(f"Sir, the time is {now}")

        # DATE
        elif "date" in query:
            today = datetime.datetime.now().strftime("%d %B %Y")
            speak(f"Today is {today}")

        # WEATHER
        elif "weather" in query:
            speak("Which city sir?")
            city = take_command()

            if city:
                get_weather(city)
            else:
                speak("I did not hear the city name.")

        # JOKE
        elif "joke" in query:
            speak("Why do programmers prefer dark mode? Because light attracts bugs.")

        # OPEN APPLICATIONS
        elif "open notepad" in query:
            speak("Opening Notepad.")
            os.system("notepad")

        elif "open camera" in query:
            speak("Opening Camera.")
            os.system("start microsoft.windows.camera:")

        # SYSTEM TASKS
        elif "shutdown" in query:
            speak("Shutting down the system.")
            os.system("shutdown /s /t 1")

        elif "restart" in query:
            speak("Restarting the system.")
            os.system("shutdown /r /t 1")

        # GOOGLE SEARCH
        elif query.startswith("search "):
            search_query = query.replace("search", "", 1).strip()

            if search_query:
                speak(f"Searching Google for {search_query}")
                webbrowser.open(
                    f"https://www.google.com/search?q={search_query}"
                )

        else:
            speak("Sorry, I did not understand that command.")


# -------------------- RUN PROGRAM --------------------
if __name__ == "__main__":
    while True:
        if hotword_detect():
            speak("Yes sir?")
            jarvis()