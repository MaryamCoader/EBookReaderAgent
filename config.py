"""
Configuration settings for EBookReaderAgent
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# LLM Configuration
DEFAULT_LLM = os.getenv("DEFAULT_LLM", "gemini")  # 'gemini' or 'openai'
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

# Reading Configuration
WORDS_PER_MINUTE = 200  # Average reading speed

# File Configuration
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
ALLOWED_EXTENSIONS = {'.pdf', '.epub'}
UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"

# Chapter Detection Patterns
CHAPTER_PATTERNS = [
    r'^chapter\s+\d+',
    r'^chapter\s+[ivxlcdm]+',
    r'^\d+\.\s+\w+',
    r'^part\s+\d+',
    r'^section\s+\d+',
    r'^unit\s+\d+',
]

# Summary Configuration
MAX_SUMMARY_LENGTH = 500  # words
MAX_TAKEAWAYS = 10
MAX_QUOTES = 10

# API Configuration
API_TIMEOUT = 60  # seconds
MAX_RETRIES = 3

# Prompt Templates Path
PROMPTS_DIR = "prompts"

# Web Server Configuration
HOST = "0.0.0.0"
PORT = 8000
STREAMLIT_PORT = 8501
