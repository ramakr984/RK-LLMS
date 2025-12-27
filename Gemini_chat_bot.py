import os
import time
import speech_recognition as sr
import pyttsx3
import google.generativeai as genai
from PIL import Image

# ==========================================
# 1. CONFIGURATION
# ==========================================
# Get Key: https://aistudio.google.com/
os.environ["GEMINI_API_KEY"] = "YOUR_API_KEY_HERE"

genai.configure(api_key=os.environ["GEMINI_API_KEY"])

# We use 'gemini-1.5-flash' because it is fast enough for voice chat
model = genai.GenerativeModel('gemini-3-flash-preview')

# Initialize Text-to-Speech Engine
engine = pyttsx3.init()
engine.setProperty('rate', 170) # Speed of speech (lower is slower)

# ==========================================
# 2. HELPER FUNCTIONS (The Senses)
# ==========================================

def speak(text):
    """The Mouth: Converts text to audio."""
    print(f"🤖 Bot: {text}")
    engine.say(text)
    engine.runAndWait()

def listen():
    """The Ears: Listens to microphone and returns text."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("\n🎧 Listening... (Speak now)")
        r.adjust_for_ambient_noise(source)
        try:
            audio = r.listen(source, timeout=5)
            print("✅ Processing audio...")
            # Using Google's free speech recognizer (perfect for simple chats)
            text = r.recognize_google(audio)
            print(f"🗣️ You said: {text}")
            return text
        except sr.WaitTimeoutError:
            return "" # Silence
        except sr.UnknownValueError:
            return "" # Couldn't understand
        except sr.RequestError:
            return "API_ERROR"

def analyze_image(image_path, prompt="Describe this image"):
    """The Eyes: Sends an image to Gemini."""
    try:
        img = Image.open(image_path)
        print("👀 Analyzing image...")
        response = model.generate_content([prompt, img])
        return response.text
    except Exception as e:
        return f"Error loading image: {e}"

# ==========================================
# 3. THE MAIN CHAT LOOP
# ==========================================
def start_multimodal_chat():
    history = [] # Keep short memory manually
    speak("Hello! I am ready. You can speak to me, or type 'image' to show me a photo.")

    while True:
        # --- INPUT PHASE ---
        mode = input("\n[Press Enter to Speak] or [Type text]: ")
        
        user_input = ""
        image_to_process = None

        if mode.strip() == "":
            # Voice Mode
            user_input = listen()
            if not user_input:
                print("⚠️ I didn't hear anything. Try again.")
                continue
        else:
            # Text/Image Mode
            user_input = mode
            
        # Check for commands
        if user_input.lower() in ["exit", "quit", "stop"]:
            speak("Goodbye!")
            break
        
        # Check if user wants to send an image
        if "image:" in user_input.lower():
            # Expected format: "image: cat.jpg"
            parts = user_input.split(":", 1)
            image_path = parts[1].strip()
            
            # Ask what to do with the image
            speak("I see the file. What should I look for?")
            prompt = input("Question about image: ")
            
            # Send to Gemini Vision
            response_text = analyze_image(image_path, prompt)
            speak(response_text)
            continue

        # --- REASONING PHASE (Gemini) ---
        # We append a system instruction to keep answers short for voice
        full_prompt = f"User said: '{user_input}'. Reply conversationally in 2 sentences."
        
        try:
            response = model.generate_content(full_prompt)
            reply = response.text.replace("*", "") # Clean up markdown for speech
            
            # --- OUTPUT PHASE ---
            speak(reply)
            
        except Exception as e:
            print(f"Gemini Error: {e}")

if __name__ == "__main__":
    start_multimodal_chat()