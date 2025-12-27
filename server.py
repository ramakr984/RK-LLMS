from flask import Flask, render_template, request, jsonify, send_from_directory
import os
from PIL import Image
import pyttsx3
import threading
from llm_wrapper import get_llm_handler

# Initialize Flask App
app = Flask(__name__, static_folder='web', template_folder='web')

# TTS Engine (Running in a separate thread to avoid blocking Flask)
def speak_text(text):
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 170)
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"TTS Error: {e}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('web', path)

@app.route('/chat', methods=['POST'])
def chat():
    text_input = request.form.get('text', '')
    
    # Get dynamic settings from request
    api_key = request.form.get('api_key')
    provider = request.form.get('provider', 'gemini')
    model_name = request.form.get('model', 'gemini-1.5-flash')
    
    image_file = request.files.get('image')
    
    # Fallback to Environment Variables if key is missing
    if not api_key:
        env_key_name = f"{provider.upper()}_API_KEY"
        api_key = os.environ.get(env_key_name)
    
    if not api_key:
        return jsonify({'response': f"Error: API Key for {provider} is missing. Set it in Settings or .env as {provider.upper()}_API_KEY"})

    try:
        # Get appropriate handler
        handler = get_llm_handler(provider, api_key)
        
        response_text = ""
        
        # multimodal - if image exists
        if image_file:
            img = Image.open(image_file)
            prompt = text_input if text_input else "Describe this image"
            # Pass model_name down
            response_text = handler.generate_content(prompt, image_data=img, model_name=model_name)
        else:
            # text only
            response_text = handler.generate_content(text_input, model_name=model_name)

        # Clean up text (Markdown symbols) for speech
        clean_text = response_text.replace("*", "").replace("#", "")
        
        # Speak asynchronously (Optional feature, toggleable in future)
        threading.Thread(target=speak_text, args=(clean_text,)).start()
        
        return jsonify({'response': response_text})

    except Exception as e:
        return jsonify({'response': f"Error: {str(e)}"})

@app.route('/generate-audio', methods=['POST'])
def generate_audio():
    # Placeholder for advanced TTS (e.g., OpenAI Audio API)
    # For now, we can reuse the system TTS or implementation specifics later
    return jsonify({'response': "Audio generation feature coming soon via OpenAI/ElevenLabs API."})

@app.route('/generate-video', methods=['POST'])
def generate_video():
    # Placeholder for Video Generation
    # Standard LLMs don't generate video bytes directly yet. 
    # This would typically interact with Replicate, Luma, or Runway APIs.
    return jsonify({'response': "Video generation requires external APIs like Replicate or Luma. This is a placeholder."})

if __name__ == '__main__':
    print("🚀 Premium Multi-LLM Server Running at http://localhost:5000")
    app.run(debug=True, port=5000)
