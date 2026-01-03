"""
EBookReaderAgent - Main Agent Class
AI-powered eBook reader and analyzer
"""
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

from utils.book_parser import BookParser, BookMetadata, Chapter
from utils.llm_service import LLMService
from config import MAX_TAKEAWAYS, MAX_QUOTES


@dataclass
class AnalysisResult:
    """Result of book analysis"""
    success: bool
    data: Any = None
    error: str = ""


class EBookReaderAgent:
    """
    EBookReaderAgent - AI-powered eBook reader and analyzer

    Features:
    - PDF and ePub parsing
    - Chapter-wise summaries
    - Key takeaways extraction
    - Quote extraction
    - Q&A system
    - Full book analysis
    """

    def __init__(self, llm_provider: Optional[str] = None):
        """
        Initialize EBookReaderAgent

        Args:
            llm_provider: LLM provider ('gemini' or 'openai')
        """
        self.parser = BookParser()
        self.llm_service: Optional[LLMService] = None
        self._llm_provider = llm_provider
        self.book_loaded = False

        # Initialize LLM service
        try:
            self.llm_service = LLMService(provider=llm_provider)
        except ValueError as e:
            print(f"Warning: LLM service initialization failed: {e}")
            print("AI features will not be available until API key is configured.")

    @property
    def metadata(self) -> Optional[BookMetadata]:
        """Get book metadata"""
        return self.parser.metadata

    def load_book(self, file_path: str) -> Dict[str, Any]:
        """
        Load and parse a book file

        Args:
            file_path: Path to PDF/ePub file or URL

        Returns:
            Dictionary with success status and metadata/error
        """
        result = self.parser.parse(file_path)

        if result['success']:
            self.book_loaded = True

        return result

    def get_book_info(self) -> Dict[str, Any]:
        """
        Get book information

        Returns:
            Dictionary with book metadata
        """
        if not self.book_loaded or not self.metadata:
            return {"success": False, "error": "No book loaded"}

        return {
            "success": True,
            "info": {
                "title": self.metadata.title,
                "author": self.metadata.author,
                "total_pages": self.metadata.total_pages,
                "total_words": self.metadata.total_words,
                "file_type": self.metadata.file_type,
                "num_chapters": len(self.metadata.chapters),
                "reading_time": self.metadata.reading_time_formatted,
                "reading_time_minutes": self.metadata.reading_time_minutes,
                "chapters": [
                    {
                        "number": ch.number,
                        "title": ch.title,
                        "word_count": ch.word_count
                    }
                    for ch in self.metadata.chapters
                ]
            }
        }

    def get_chapter_list(self) -> List[Dict[str, Any]]:
        """Get list of chapters"""
        if not self.book_loaded or not self.metadata:
            return []

        return [
            {
                "number": ch.number,
                "title": ch.title,
                "word_count": ch.word_count
            }
            for ch in self.metadata.chapters
        ]

    def get_chapter_content(self, chapter_number: int) -> Optional[str]:
        """Get content of a specific chapter"""
        chapter = self.parser.get_chapter(chapter_number)
        return chapter.content if chapter else None

    def summarize_chapter(self, chapter_number: int) -> AnalysisResult:
        """
        Summarize a specific chapter

        Args:
            chapter_number: Chapter number (1-indexed)

        Returns:
            AnalysisResult with summary
        """
        if not self.book_loaded:
            return AnalysisResult(success=False, error="No book loaded")

        if not self.llm_service:
            return AnalysisResult(success=False, error="LLM service not available")

        chapter = self.parser.get_chapter(chapter_number)
        if not chapter:
            return AnalysisResult(
                success=False,
                error=f"Chapter {chapter_number} not found"
            )

        try:
            summary = self.llm_service.summarize_chapter(
                chapter.title,
                chapter.content
            )
            return AnalysisResult(
                success=True,
                data={
                    "chapter_number": chapter_number,
                    "chapter_title": chapter.title,
                    "summary": summary
                }
            )
        except Exception as e:
            return AnalysisResult(success=False, error=str(e))

    def summarize_all_chapters(self) -> AnalysisResult:
        """
        Summarize all chapters

        Returns:
            AnalysisResult with all summaries
        """
        if not self.book_loaded or not self.metadata:
            return AnalysisResult(success=False, error="No book loaded")

        if not self.llm_service:
            return AnalysisResult(success=False, error="LLM service not available")

        summaries = []
        for chapter in self.metadata.chapters:
            try:
                summary = self.llm_service.summarize_chapter(
                    chapter.title,
                    chapter.content
                )
                summaries.append({
                    "chapter_number": chapter.number,
                    "chapter_title": chapter.title,
                    "summary": summary
                })
            except Exception as e:
                summaries.append({
                    "chapter_number": chapter.number,
                    "chapter_title": chapter.title,
                    "error": str(e)
                })

        return AnalysisResult(success=True, data=summaries)

    def get_key_takeaways(self, num_takeaways: int = MAX_TAKEAWAYS) -> AnalysisResult:
        """
        Extract key takeaways from the book

        Args:
            num_takeaways: Number of takeaways to extract

        Returns:
            AnalysisResult with takeaways
        """
        if not self.book_loaded:
            return AnalysisResult(success=False, error="No book loaded")

        if not self.llm_service:
            return AnalysisResult(success=False, error="LLM service not available")

        try:
            content = self.parser.get_all_text()
            takeaways = self.llm_service.get_key_takeaways(content, num_takeaways)
            return AnalysisResult(
                success=True,
                data={
                    "num_takeaways": num_takeaways,
                    "takeaways": takeaways
                }
            )
        except Exception as e:
            return AnalysisResult(success=False, error=str(e))

    def ask_question(
        self,
        question: str,
        chapter_number: Optional[int] = None
    ) -> AnalysisResult:
        """
        Ask a question about the book content

        Args:
            question: Question to ask
            chapter_number: Optional chapter to focus on

        Returns:
            AnalysisResult with answer
        """
        if not self.book_loaded:
            return AnalysisResult(success=False, error="No book loaded")

        if not self.llm_service:
            return AnalysisResult(success=False, error="LLM service not available")

        try:
            if chapter_number:
                chapter = self.parser.get_chapter(chapter_number)
                if not chapter:
                    return AnalysisResult(
                        success=False,
                        error=f"Chapter {chapter_number} not found"
                    )
                context = chapter.content
                chapter_title = chapter.title
            else:
                context = self.parser.get_all_text()
                chapter_title = ""

            answer = self.llm_service.ask_question(question, context, chapter_title)
            return AnalysisResult(
                success=True,
                data={
                    "question": question,
                    "chapter": chapter_number,
                    "answer": answer
                }
            )
        except Exception as e:
            return AnalysisResult(success=False, error=str(e))

    def get_important_quotes(self, num_quotes: int = MAX_QUOTES) -> AnalysisResult:
        """
        Extract important quotes from the book

        Args:
            num_quotes: Number of quotes to extract

        Returns:
            AnalysisResult with quotes
        """
        if not self.book_loaded:
            return AnalysisResult(success=False, error="No book loaded")

        if not self.llm_service:
            return AnalysisResult(success=False, error="LLM service not available")

        try:
            content = self.parser.get_all_text()
            quotes = self.llm_service.extract_quotes(content, num_quotes)
            return AnalysisResult(
                success=True,
                data={
                    "num_quotes": num_quotes,
                    "quotes": quotes
                }
            )
        except Exception as e:
            return AnalysisResult(success=False, error=str(e))

    def analyze_book(
        self,
        include_summaries: bool = True,
        include_takeaways: bool = True,
        include_quotes: bool = True
    ) -> AnalysisResult:
        """
        Perform full book analysis

        Args:
            include_summaries: Include chapter summaries
            include_takeaways: Include key takeaways
            include_quotes: Include important quotes

        Returns:
            AnalysisResult with full analysis
        """
        if not self.book_loaded or not self.metadata:
            return AnalysisResult(success=False, error="No book loaded")

        if not self.llm_service:
            return AnalysisResult(success=False, error="LLM service not available")

        try:
            content = self.parser.get_all_text()

            # Full analysis using LLM
            analysis = self.llm_service.analyze_book(
                content,
                self.metadata.title,
                self.metadata.author
            )

            result_data = {
                "book_info": self.get_book_info()['info'],
                "full_analysis": analysis
            }

            # Add optional components
            if include_summaries:
                summaries_result = self.summarize_all_chapters()
                if summaries_result.success:
                    result_data["chapter_summaries"] = summaries_result.data

            if include_takeaways:
                takeaways_result = self.get_key_takeaways()
                if takeaways_result.success:
                    result_data["key_takeaways"] = takeaways_result.data

            if include_quotes:
                quotes_result = self.get_important_quotes()
                if quotes_result.success:
                    result_data["quotes"] = quotes_result.data

            return AnalysisResult(success=True, data=result_data)

        except Exception as e:
            return AnalysisResult(success=False, error=str(e))

    def set_llm_provider(self, provider: str):
        """
        Switch LLM provider

        Args:
            provider: 'gemini' or 'openai'
        """
        if self.llm_service:
            self.llm_service.set_provider(provider)
        else:
            self.llm_service = LLMService(provider=provider)

    def cleanup(self):
        """Clean up resources"""
        self.parser.cleanup()

    def __del__(self):
        """Destructor"""
        self.cleanup()
