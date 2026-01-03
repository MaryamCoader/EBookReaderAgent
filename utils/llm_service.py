"""
LLM Service - Integration with Gemini and OpenAI
"""
import os
from typing import Optional, Dict, Any
from abc import ABC, abstractmethod

from config import (
    GEMINI_API_KEY, OPENAI_API_KEY,
    DEFAULT_LLM, GEMINI_MODEL, OPENAI_MODEL,
    API_TIMEOUT, MAX_RETRIES, PROMPTS_DIR
)


class BaseLLM(ABC):
    """Base class for LLM providers"""

    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Generate response from LLM"""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if LLM is available"""
        pass


class GeminiLLM(BaseLLM):
    """Google Gemini LLM integration"""

    def __init__(self):
        self.api_key = GEMINI_API_KEY
        self.model_name = GEMINI_MODEL
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self._client = genai.GenerativeModel(self.model_name)
            except ImportError:
                raise ImportError("google-generativeai not installed. Run: pip install google-generativeai")
        return self._client

    def is_available(self) -> bool:
        return bool(self.api_key)

    def generate(self, prompt: str) -> str:
        if not self.is_available():
            raise ValueError("Gemini API key not configured")

        try:
            client = self._get_client()
            response = client.generate_content(prompt)
            return response.text
        except Exception as e:
            raise Exception(f"Gemini API error: {str(e)}")


class OpenAILLM(BaseLLM):
    """OpenAI LLM integration"""

    def __init__(self):
        self.api_key = OPENAI_API_KEY
        self.model_name = OPENAI_MODEL
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError("openai not installed. Run: pip install openai")
        return self._client

    def is_available(self) -> bool:
        return bool(self.api_key)

    def generate(self, prompt: str) -> str:
        if not self.is_available():
            raise ValueError("OpenAI API key not configured")

        try:
            client = self._get_client()
            response = client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are a helpful book analysis assistant."},
                    {"role": "user", "content": prompt}
                ],
                timeout=API_TIMEOUT
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")


class LLMService:
    """LLM Service for managing different LLM providers"""

    def __init__(self, provider: Optional[str] = None):
        """
        Initialize LLM service

        Args:
            provider: LLM provider ('gemini' or 'openai'). Defaults to config.
        """
        self.provider = provider or DEFAULT_LLM
        self._llm: Optional[BaseLLM] = None
        self._init_provider()

    def _init_provider(self):
        """Initialize the selected LLM provider"""
        if self.provider == "gemini":
            self._llm = GeminiLLM()
        elif self.provider == "openai":
            self._llm = OpenAILLM()
        else:
            raise ValueError(f"Unknown LLM provider: {self.provider}")

        if not self._llm.is_available():
            # Try fallback
            if self.provider == "gemini" and OPENAI_API_KEY:
                print(f"Gemini not available, falling back to OpenAI")
                self._llm = OpenAILLM()
                self.provider = "openai"
            elif self.provider == "openai" and GEMINI_API_KEY:
                print(f"OpenAI not available, falling back to Gemini")
                self._llm = GeminiLLM()
                self.provider = "gemini"
            else:
                raise ValueError("No LLM API key configured. Set GEMINI_API_KEY or OPENAI_API_KEY in .env")

    def set_provider(self, provider: str):
        """Switch LLM provider"""
        self.provider = provider
        self._init_provider()

    def generate(self, prompt: str) -> str:
        """Generate response using current LLM"""
        return self._llm.generate(prompt)

    def load_prompt_template(self, template_name: str) -> str:
        """Load a prompt template from file"""
        template_path = os.path.join(PROMPTS_DIR, f"{template_name}.txt")
        if os.path.exists(template_path):
            with open(template_path, 'r', encoding='utf-8') as f:
                return f.read()
        return ""

    def summarize_chapter(self, chapter_title: str, chapter_content: str) -> str:
        """Generate chapter summary"""
        template = self.load_prompt_template("chapter_summary_prompt")
        if not template:
            template = """Please provide a comprehensive summary of the following chapter in about 500 words.
Focus on the main ideas, key arguments, and important details.

Chapter Title: {title}

Chapter Content:
{content}

Please provide:
1. Main Topic/Theme
2. Key Points (bullet points)
3. Summary (2-3 paragraphs)
4. Important concepts or terms mentioned"""

        prompt = template.format(title=chapter_title, content=chapter_content[:15000])
        return self.generate(prompt)

    def get_key_takeaways(self, book_content: str, num_takeaways: int = 10) -> str:
        """Extract key takeaways from book"""
        template = self.load_prompt_template("key_takeaways_prompt")
        if not template:
            template = """Analyze the following book content and extract the top {num} key takeaways.
Each takeaway should be:
- Actionable and practical
- Clear and concise (1-2 sentences)
- Valuable for the reader

Book Content:
{content}

Please provide {num} key takeaways in numbered format."""

        prompt = template.format(content=book_content[:20000], num=num_takeaways)
        return self.generate(prompt)

    def ask_question(self, question: str, context: str, chapter_title: str = "") -> str:
        """Answer a question about the book content"""
        template = self.load_prompt_template("question_prompt")
        if not template:
            template = """Based on the following book content, please answer the question thoroughly and accurately.
If the answer cannot be found in the content, say so.

{chapter_info}

Content:
{context}

Question: {question}

Please provide a detailed answer based on the content above."""

        chapter_info = f"Chapter: {chapter_title}" if chapter_title else ""
        prompt = template.format(
            chapter_info=chapter_info,
            context=context[:15000],
            question=question
        )
        return self.generate(prompt)

    def extract_quotes(self, content: str, num_quotes: int = 10) -> str:
        """Extract important quotes from content"""
        template = self.load_prompt_template("quotes_prompt")
        if not template:
            template = """Extract the {num} most important, memorable, or impactful quotes from the following text.
For each quote, briefly explain why it's significant.

Text:
{content}

Please provide {num} quotes in this format:
1. "Quote text here"
   - Why it's important: Brief explanation

Focus on quotes that:
- Capture key ideas or themes
- Are memorable or thought-provoking
- Provide actionable wisdom
- Represent the author's main arguments"""

        prompt = template.format(content=content[:15000], num=num_quotes)
        return self.generate(prompt)

    def analyze_book(self, content: str, title: str, author: str) -> str:
        """Perform full book analysis"""
        prompt = f"""Provide a comprehensive analysis of the following book.

Title: {title}
Author: {author}

Content (excerpt):
{content[:20000]}

Please provide:

1. **Overview**
   - Main theme and purpose of the book
   - Target audience
   - Genre/Category

2. **Key Themes**
   - List and explain the main themes

3. **Summary**
   - A comprehensive summary (3-4 paragraphs)

4. **Key Takeaways**
   - Top 10 actionable insights

5. **Notable Quotes**
   - 5 memorable quotes from the text

6. **Strengths and Weaknesses**
   - What the book does well
   - Areas that could be improved

7. **Recommendation**
   - Who should read this book
   - Overall rating (1-5) with explanation"""

        return self.generate(prompt)
