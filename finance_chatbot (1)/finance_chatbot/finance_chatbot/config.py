import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'financesupersecret')
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')


    # Optional: point to a remote/local Ollama server like http://localhost:11434 or http://host.docker.internal:11434
    OLLAMA_HOST = os.environ.get('OLLAMA_HOST')
    # Add any other global configs here

