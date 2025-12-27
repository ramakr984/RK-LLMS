import os
import google.generativeai as genai
# try-except blocks for optional dependencies to avoid crashing if libraries aren't installed
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

try:
    import anthropic
except ImportError:
    anthropic = None

class LLMHandler:
    """Base class for LLM interactions."""
    def generate_content(self, prompt, image_data=None, model_name=None):
        raise NotImplementedError

class GeminiHandler(LLMHandler):
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
    
    def generate_content(self, prompt, image_data=None, model_name='gemini-1.5-flash'):
        model = genai.GenerativeModel(model_name)
        try:
            if image_data:
                # Expecting image_data to be a PIL Image or similar compatible format
                response = model.generate_content([prompt, image_data])
            else:
                response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Gemini Error: {str(e)}"

class OpenAIHandler(LLMHandler):
    def __init__(self, api_key):
        if not OpenAI:
            raise ImportError("OpenAI library not installed. Run `pip install openai`")
        self.client = OpenAI(api_key=api_key)

    def generate_content(self, prompt, image_data=None, model_name='gpt-4o'):
        # Note: robust image handling for OpenAI requires base64 encoding usually.
        # For simplicity in this version, we'll focus on text unless image logic is added.
        messages = [{"role": "user", "content": prompt}]
        
        # Simple text handling for now
        try:
            response = self.client.chat.completions.create(
                model=model_name,
                messages=messages
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"OpenAI Error: {str(e)}"

class AnthropicHandler(LLMHandler):
    def __init__(self, api_key):
        if not anthropic:
            raise ImportError("Anthropic library not installed. Run `pip install anthropic`")
        self.client = anthropic.Anthropic(api_key=api_key)

    def generate_content(self, prompt, image_data=None, model_name='claude-3-5-sonnet-20240620'):
        try:
            message = self.client.messages.create(
                model=model_name,
                max_tokens=1024,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return message.content[0].text
        except Exception as e:
            return f"Anthropic Error: {str(e)}"

def get_llm_handler(provider, api_key):
    if provider == 'gemini':
        return GeminiHandler(api_key)
    elif provider == 'openai':
        return OpenAIHandler(api_key)
    elif provider == 'anthropic':
        return AnthropicHandler(api_key)
    else:
        # Default fallback or error
        raise ValueError(f"Unknown provider: {provider}")
