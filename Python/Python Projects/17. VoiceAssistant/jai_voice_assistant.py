
import tkinter as tk
import threading
import datetime
import time
import math
import webbrowser
import urllib.parse
import random

import pyttsx3
import speech_recognition as sr
import wikipedia
import pyjokes
import requests
import feedparser


# =====================================================
# JAI SETTINGS
# =====================================================

ASSISTANT_NAME = "JAI"

BG = "#10152D"
WHITE = "#FFFFFF"
BLUE = "#39C5FF"
PURPLE = "#A66CFF"

assistant_state = "starting"
stop_event = threading.Event()
is_listening = True


# =====================================================
# GUI
# =====================================================

root = tk.Tk()
root.title("JAI - Hands-Free AI Voice Assistant")
root.geometry("800x700")
root.resizable(False, False)
root.configure(bg=BG)

status_var = tk.StringVar(
    value="Starting JAI..."
)

command_var = tk.StringVar(
    value="Initializing microphone..."
)

answer_var = tk.StringVar(
    value="Hello! I am JAI. Start speaking naturally."
)


# =====================================================
# UI UPDATE FUNCTIONS
# =====================================================

def update_status(message, state=None):

    global assistant_state

    if state:
        assistant_state = state

    if root.winfo_exists():
        root.after(
            0,
            lambda: status_var.set(message)
        )


def update_command(message):

    if root.winfo_exists():
        root.after(
            0,
            lambda: command_var.set(message)
        )


def update_answer(message):

    if root.winfo_exists():
        root.after(
            0,
            lambda: answer_var.set(message)
        )


# =====================================================
# SIRI-INSPIRED ANIMATED ORB
# =====================================================

canvas = tk.Canvas(
    root,
    width=500,
    height=390,
    bg=BG,
    highlightthickness=0
)

canvas.pack(pady=5)


def draw_orb():

    if not root.winfo_exists():
        return

    canvas.delete("orb")

    colors = {
        "starting": "#638BFF",
        "listening": "#36D9FF",
        "thinking": "#65A5FF",
        "speaking": "#C084FC",
        "idle": "#638BFF",
        "error": "#FF6464"
    }

    color = colors.get(
        assistant_state,
        "#638BFF"
    )

    pulse = math.sin(time.time() * 5) * 10

    cx = 250
    cy = 180
    radius = 80 + pulse

    # Outer rings
    for i in range(5):

        r = radius + i * 14

        canvas.create_oval(
            cx - r,
            cy - r,
            cx + r,
            cy + r,
            outline=color,
            width=2,
            stipple="gray50",
            tags="orb"
        )

    # Orb layers
    orb_colors = [
        "#253B80",
        "#3156B8",
        "#4779D8",
        "#649EFF",
        "#9ACDFF",
        "#E5F7FF"
    ]

    for i, orb_color in enumerate(orb_colors):

        r = radius - i * 12

        if r > 0:

            canvas.create_oval(
                cx - r,
                cy - r,
                cx + r,
                cy + r,
                fill=orb_color,
                outline="",
                tags="orb"
            )

    # Inner light
    canvas.create_oval(
        cx - 15,
        cy - 15,
        cx + 15,
        cy + 15,
        fill="white",
        outline="",
        tags="orb"
    )

    canvas.create_text(
        cx,
        330,
        text=assistant_state.upper(),
        fill=color,
        font=("Arial", 15, "bold"),
        tags="orb"
    )

    root.after(40, draw_orb)


# =====================================================
# EDUCATIONAL KNOWLEDGE
# =====================================================

knowledge = {

    "machine learning": """
    Machine Learning is a branch of Artificial Intelligence.

    It allows computers to learn patterns from data and
    make predictions or decisions without being explicitly
    programmed for every situation.

    For example, imagine you have 1,000 pictures of cats
    and dogs. You train a machine learning model using
    those pictures.

    After learning their patterns, the model can identify
    whether a new picture contains a cat or a dog.

    There are three main types of Machine Learning:

    One: Supervised Learning. The model learns from
    labeled data.

    Two: Unsupervised Learning. The model discovers
    patterns in data without labels.

    Three: Reinforcement Learning. The model learns
    through rewards and penalties.

    Machine Learning is used in recommendation systems,
    fraud detection, medical applications and forecasting.
    """,

    "ml": """
    ML stands for Machine Learning.

    It is a branch of Artificial Intelligence that helps
    computers learn from data and make predictions.

    For example, an email spam filter learns from previous
    emails to identify unwanted messages.

    The three major types are supervised learning,
    unsupervised learning and reinforcement learning.
    """,

    "artificial intelligence": """
    Artificial Intelligence, also called AI, is a field
    of computer science that creates systems capable of
    performing tasks that normally require human
    intelligence.

    Examples include understanding language, recognizing
    images, solving problems and making decisions.

    Machine Learning is one part of Artificial Intelligence.

    AI is used in virtual assistants, self-driving systems,
    chatbots, healthcare and many other applications.
    """,

    "ai": """
    AI stands for Artificial Intelligence.

    It helps computers perform tasks such as understanding
    language, recognizing images, solving problems and
    making decisions.

    For example, voice assistants and chatbots use AI.
    Machine Learning is one important part of AI.
    """,

    "deep learning": """
    Deep Learning is a specialized part of Machine Learning.

    It uses artificial neural networks with multiple layers
    to learn complex patterns from large amounts of data.

    For example, deep learning can recognize faces,
    understand speech and identify objects in images.

    It is commonly used in computer vision, speech
    recognition and Generative AI.
    """,

    "generative ai": """
    Generative AI is a type of Artificial Intelligence
    that can create new content.

    It can generate text, images, audio, video and code.

    For example, ChatGPT can generate text, and image
    generation systems can create pictures from descriptions.

    Generative AI commonly uses large models trained
    on large datasets.
    """,

    "rag": """
    RAG stands for Retrieval Augmented Generation.

    It combines information retrieval with a language model.

    First, the system searches for relevant information
    from documents or a knowledge database.

    Next, it provides that information to a language model.

    Finally, the language model generates an answer using
    the retrieved information.

    For example, imagine a company has 500 PDF documents.

    Instead of manually searching all the documents,
    an employee can ask a question to a RAG chatbot.

    The chatbot retrieves relevant information and
    generates an answer based on those documents.

    RAG is commonly used for enterprise chatbots,
    document search and knowledge management.
    """,

    "python": """
    Python is a popular, high-level programming language.

    It has a simple and readable syntax, which makes
    it useful for beginners and professionals.

    Python is used in web development, automation,
    data science, Machine Learning, Artificial Intelligence
    and software development.

    For example, print Hello World in Python using:

    print open bracket Hello World close bracket.

    Popular Python libraries include NumPy, Pandas,
    Matplotlib, Scikit-learn and TensorFlow.
    """,

    "llm": """
    LLM stands for Large Language Model.

    It is an AI model trained on large amounts of text
    to understand and generate human-like language.

    LLMs can answer questions, summarize documents,
    generate code and assist with writing.

    Examples include GPT and other large language models.

    LLMs are widely used in chatbots, RAG systems
    and AI applications.
    """,

    "agentic ai": """
    Agentic AI refers to AI systems that can work toward
    goals by planning tasks and taking actions.

    An AI agent may use tools, call APIs, search information
    and complete multiple steps.

    For example, a travel-planning agent could search for
    hotels, compare options and prepare an itinerary.

    Agentic AI systems can use language models,
    tools, memory and workflow orchestration.
    """
}


# =====================================================
# QUESTION ANSWERING
# =====================================================

def find_knowledge(question):

    question = question.lower().strip()

    # Match known educational topics, including common short forms.
    for topic, explanation in knowledge.items():

        if topic in question:
            return explanation.strip()

    # Handle common abbreviated or slightly incomplete questions.
    if "machine" in question and ("learn" in question or question in {
        "what is machine", "machine", "explain machine"
    }):
        return knowledge["machine learning"].strip()

    if question in {"what is ml", "explain ml", "ml", "define ml"}:
        return knowledge["ml"].strip()

    if question in {"what is ai", "explain ai", "ai", "define ai"}:
        return knowledge["ai"].strip()

    return None


def answer_question(question):

    """
    Answer known topics first.
    If no built-in explanation exists, try Wikipedia.
    """

    known_answer = find_knowledge(question)

    if known_answer:
        return known_answer

    try:

        # Clean common question phrases
        topic = question.lower()

        remove_words = [
            "what is",
            "what are",
            "who is",
            "who are",
            "explain",
            "tell me about",
            "define",
            "give me information about"
        ]

        for word in remove_words:

            topic = topic.replace(word, "")

        topic = topic.strip(" ?.")

        if not topic:
            return "Please tell me what you want to know."

        wikipedia.set_lang("en")

        result = wikipedia.summary(
            topic,
            sentences=5,
            auto_suggest=True
        )

        return result

    except wikipedia.exceptions.DisambiguationError as error:

        choices = ", ".join(error.options[:4])

        return (
            "There are multiple topics with that name. "
            "Please be more specific. Some possibilities are "
            + choices
        )

    except Exception as error:

        print("Knowledge lookup error:", error)

        return (
            "I could not find a reliable explanation "
            "for that question. Please try asking in "
            "a different way."
        )


# =====================================================
# WEATHER
# =====================================================

def get_weather(city):

    try:

        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={
                "name": city,
                "count": 1
            },
            timeout=10
        ).json()

        if not geo.get("results"):
            return "I could not find that city."

        place = geo["results"][0]

        weather = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "weather_code"
                )
            },
            timeout=10
        ).json()

        current = weather["current"]

        return (
            f"The current temperature in {place['name']} "
            f"is {current['temperature_2m']} degrees Celsius. "
            f"Humidity is {current['relative_humidity_2m']} percent."
        )

    except Exception as error:

        print("Weather error:", error)

        return "Sorry, I could not get the weather information."


# =====================================================
# NEWS
# =====================================================

def get_news():

    try:

        news = feedparser.parse(
            "https://feeds.bbci.co.uk/news/rss.xml"
        )

        if not news.entries:
            return "Sorry, I could not get the latest news."

        headlines = [
            article.title
            for article in news.entries[:5]
        ]

        return (
            "Here are the latest headlines. "
            + ". ".join(headlines)
        )

    except Exception as error:

        print("News error:", error)

        return "Sorry, I could not get the news."


# =====================================================
# COMMAND HANDLER
# =====================================================

def process_command(command):

    command = command.lower().strip()

    update_command("You: " + command)

    update_status(
        "JAI is thinking...",
        "thinking"
    )

    # Greetings
    if command in [
        "hello",
        "hi",
        "hey",
        "hello jai",
        "hi jai",
        "hey jai"
    ]:

        return (
            "Hello! How are you today? "
            "I am JAI, your personal voice assistant. "
            "You can ask me questions about technology, "
            "programming, Artificial Intelligence and more."
        )

    # Identity
    if "who are you" in command or "your name" in command:

        return (
            "I am JAI, your personal hands-free voice assistant. "
            "You can speak naturally and ask me questions."
        )

    # How are you
    if "how are you" in command:

        return "I am doing great. Thank you for asking!"

    # Time
    if "time" in command:

        current_time = datetime.datetime.now().strftime(
            "%I:%M %p"
        )

        return "The current time is " + current_time

    # Date
    if "date" in command:

        current_date = datetime.datetime.now().strftime(
            "%d %B %Y"
        )

        return "Today's date is " + current_date

    # Open websites
    if "open youtube" in command:

        webbrowser.open("https://www.youtube.com")
        return "Opening YouTube."

    if "open google" in command:

        webbrowser.open("https://www.google.com")
        return "Opening Google."

    if "open github" in command:

        webbrowser.open("https://github.com")
        return "Opening GitHub."

    # Google search
    if command.startswith("search for") or command.startswith("search"):

        query = command.replace("search for", "", 1)
        query = query.replace("search", "", 1).strip()

        if query:

            url = (
                "https://www.google.com/search?q="
                + urllib.parse.quote_plus(query)
            )

            webbrowser.open(url)

            return "I am searching Google for " + query

    # Weather
    if "weather" in command:

        city = command.split("weather", 1)[1].strip()

        if city.startswith("in "):
            city = city[3:].strip()

        if city:
            return get_weather(city)

        return (
            "Please tell me the city name. "
            "For example, weather in Hyderabad."
        )

    # News
    if "news" in command:

        return get_news()

    # Jokes
    if "joke" in command:

        return pyjokes.get_joke()

    # Wikipedia
    if "wikipedia" in command:

        topic = command.replace("wikipedia", "").strip()

        if topic:
            return answer_question(topic)

        return "Which topic would you like me to search on Wikipedia?"

    # Stop current listening session
    if "stop listening" in command:

        return (
            "Okay. I will take a short break and "
            "start listening again."
        )

    # Exit
    if any(word in command for word in [
        "exit",
        "close assistant",
        "shut down jai",
        "goodbye jai"
    ]):

        return "__EXIT__"

    # All other questions
    return answer_question(command)


# =====================================================
# CONTINUOUS VOICE ASSISTANT
# =====================================================

def assistant_loop():

    global is_listening

    # Initialize voice engine in this worker thread
    try:

        engine = pyttsx3.init("sapi5")

        voices = engine.getProperty("voices")

        if len(voices) > 1:
            engine.setProperty("voice", voices[1].id)

        engine.setProperty("rate", 175)
        engine.setProperty("volume", 1.0)

    except Exception as error:

        print("TTS initialization error:", error)

        update_status(
            "Voice engine error. Check pyttsx3 installation.",
            "error"
        )

        return

    recognizer = sr.Recognizer()

    # More tolerant microphone and sentence-detection settings
    recognizer.energy_threshold = 200
    recognizer.dynamic_energy_threshold = True
    recognizer.dynamic_energy_adjustment_damping = 0.15
    recognizer.dynamic_energy_ratio = 1.5
    recognizer.pause_threshold = 1.2
    recognizer.phrase_threshold = 0.3
    recognizer.non_speaking_duration = 0.6

    def speak(text):

        update_answer(text)

        update_status(
            "JAI is speaking...",
            "speaking"
        )

        try:

            engine.say(text)
            engine.runAndWait()

        except Exception as error:

            print("Speech error:", error)

    # Start greeting
    speak(
        "Hello! I am JAI. "
        "I am ready to talk with you. "
        "Ask me anything."
    )

    while not stop_event.is_set():

        try:

            update_status(
                "JAI is listening. Speak now...",
                "listening"
            )

            with sr.Microphone() as source:

                # Calibrate once to the room's background-noise level.
                if not getattr(assistant_loop, "calibrated", False):

                    update_status(
                        "Adjusting microphone. Please wait...",
                        "starting"
                    )

                    recognizer.adjust_for_ambient_noise(
                        source,
                        duration=2
                    )

                    assistant_loop.calibrated = True

                update_status(
                    "Listening... Speak your complete question.",
                    "listening"
                )

                try:
                    audio = recognizer.listen(
                        source,
                        timeout=10,
                        phrase_time_limit=20
                    )
                except sr.WaitTimeoutError:
                    continue

            if stop_event.is_set():
                break

            update_status(
                "JAI is understanding your question...",
                "thinking"
            )

            command = recognizer.recognize_google(
                audio,
                language="en-IN",
                show_all=False
            )

            if not command or len(command.strip()) < 2:
                continue

            print("You:", command)

            response = process_command(command)

            if response == "__EXIT__":

                speak("Goodbye! It was nice talking with you.")

                stop_event.set()

                break

            speak(response)

            # Brief break after stop-listening command
            if "stop listening" in command.lower():

                update_status(
                    "Taking a short break...",
                    "idle"
                )

                time.sleep(3)

            # Automatically listen again
            if not stop_event.is_set():

                update_status(
                    "I am ready for your next question.",
                    "idle"
                )

        except sr.UnknownValueError:

            update_status(
                "I didn't catch that. Please speak again.",
                "listening"
            )

            update_answer(
                "Sorry, I couldn't understand your question. "
                "Please speak clearly and try again."
            )

            continue

        except sr.RequestError:

            update_status(
                "Speech recognition needs an internet connection.",
                "error"
            )

            time.sleep(3)

        except Exception as error:

            print("Assistant error:", error)

            update_status(
                "There was a problem. Trying again...",
                "error"
            )

            time.sleep(2)

    try:
        engine.stop()
    except Exception:
        pass

    update_status(
        "JAI has stopped.",
        "idle"
    )


# =====================================================
# WINDOW DESIGN
# =====================================================

heading = tk.Label(
    root,
    text="JAI",
    font=("Arial", 34, "bold"),
    bg=BG,
    fg=WHITE
)

heading.pack(pady=(10, 0))


subtitle = tk.Label(
    root,
    text="HANDS-FREE AI VOICE ASSISTANT",
    font=("Arial", 10, "bold"),
    bg=BG,
    fg="#91A5D8"
)

subtitle.pack(pady=5)


draw_orb()


status_label = tk.Label(
    root,
    textvariable=status_var,
    font=("Arial", 12, "bold"),
    bg=BG,
    fg=BLUE
)

status_label.pack(pady=5)


command_label = tk.Label(
    root,
    textvariable=command_var,
    font=("Arial", 10),
    bg=BG,
    fg="#C7D4F5",
    wraplength=720
)

command_label.pack(pady=5)


answer_label = tk.Label(
    root,
    textvariable=answer_var,
    font=("Arial", 11),
    bg=BG,
    fg=WHITE,
    wraplength=700,
    justify="center",
    height=5
)

answer_label.pack(pady=12)


footer = tk.Label(
    root,
    text=(
        "Speak naturally  |  Ask questions  |  "
        "JAI automatically listens again"
    ),
    font=("Arial", 9),
    bg=BG,
    fg="#8393B8"
)

footer.pack(side="bottom", pady=15)


# =====================================================
# START AND CLOSE
# =====================================================

def close_application():

    stop_event.set()

    root.destroy()


root.protocol(
    "WM_DELETE_WINDOW",
    close_application
)


# Automatically start listening.
# No Speak button required.

def start_assistant():

    thread = threading.Thread(
        target=assistant_loop,
        daemon=True
    )

    thread.start()


root.after(1000, start_assistant)

root.mainloop()
