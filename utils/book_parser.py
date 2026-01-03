"""
Book Parser - PDF and ePub parsing logic
"""
import os
import re
import tempfile
import urllib.request
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field

try:
    import fitz  # PyMuPDF
    PDF_SUPPORTED = True
except ImportError:
    PDF_SUPPORTED = False

try:
    import ebooklib
    from ebooklib import epub
    from bs4 import BeautifulSoup
    EPUB_SUPPORTED = True
except ImportError:
    EPUB_SUPPORTED = False

from config import CHAPTER_PATTERNS, MAX_FILE_SIZE, ALLOWED_EXTENSIONS


@dataclass
class Chapter:
    """Represents a book chapter"""
    number: int
    title: str
    content: str
    start_page: int = 0
    end_page: int = 0
    word_count: int = 0

    def __post_init__(self):
        if self.word_count == 0:
            self.word_count = len(self.content.split())


@dataclass
class BookMetadata:
    """Book metadata information"""
    title: str = "Unknown Title"
    author: str = "Unknown Author"
    total_pages: int = 0
    total_words: int = 0
    file_path: str = ""
    file_type: str = ""
    chapters: List[Chapter] = field(default_factory=list)

    @property
    def reading_time_minutes(self) -> int:
        """Calculate estimated reading time in minutes"""
        from config import WORDS_PER_MINUTE
        return max(1, self.total_words // WORDS_PER_MINUTE)

    @property
    def reading_time_formatted(self) -> str:
        """Format reading time as hours and minutes"""
        minutes = self.reading_time_minutes
        hours = minutes // 60
        mins = minutes % 60
        if hours > 0:
            return f"{hours}h {mins}m"
        return f"{mins}m"


class BookParser:
    """Parser for PDF and ePub files"""

    def __init__(self):
        self.metadata: Optional[BookMetadata] = None
        self.raw_text: str = ""
        self._temp_file: Optional[str] = None

    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a book file (PDF or ePub)

        Args:
            file_path: Path to the book file or URL

        Returns:
            Dictionary with success status and metadata/error
        """
        try:
            # Handle URL
            if file_path.startswith(('http://', 'https://')):
                file_path = self._download_from_url(file_path)

            # Validate file
            if not os.path.exists(file_path):
                return {"success": False, "error": f"File not found: {file_path}"}

            file_size = os.path.getsize(file_path)
            if file_size > MAX_FILE_SIZE:
                return {"success": False, "error": f"File too large. Max size: {MAX_FILE_SIZE // (1024*1024)}MB"}

            ext = os.path.splitext(file_path)[1].lower()
            if ext not in ALLOWED_EXTENSIONS:
                return {"success": False, "error": f"Unsupported file type: {ext}"}

            # Parse based on file type
            if ext == '.pdf':
                return self._parse_pdf(file_path)
            elif ext == '.epub':
                return self._parse_epub(file_path)

        except Exception as e:
            return {"success": False, "error": str(e)}

    def _download_from_url(self, url: str) -> str:
        """Download file from URL to temp location"""
        try:
            # Determine file extension from URL
            ext = '.pdf' if '.pdf' in url.lower() else '.epub'

            # Create temp file
            fd, temp_path = tempfile.mkstemp(suffix=ext)
            os.close(fd)
            self._temp_file = temp_path

            # Download file
            urllib.request.urlretrieve(url, temp_path)
            return temp_path

        except Exception as e:
            raise Exception(f"Failed to download from URL: {str(e)}")

    def _parse_pdf(self, file_path: str) -> Dict[str, Any]:
        """Parse PDF file using PyMuPDF"""
        if not PDF_SUPPORTED:
            return {"success": False, "error": "PyMuPDF not installed. Run: pip install PyMuPDF"}

        try:
            doc = fitz.open(file_path)

            # Extract metadata
            metadata = doc.metadata or {}
            title = metadata.get('title', '') or os.path.basename(file_path)
            author = metadata.get('author', '') or "Unknown Author"

            # Extract all text
            full_text = ""
            page_texts = []

            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                page_texts.append(text)
                full_text += text + "\n"

            doc.close()

            self.raw_text = full_text
            total_words = len(full_text.split())

            # Detect chapters
            chapters = self._detect_chapters(full_text, page_texts)

            self.metadata = BookMetadata(
                title=title,
                author=author,
                total_pages=len(page_texts),
                total_words=total_words,
                file_path=file_path,
                file_type="PDF",
                chapters=chapters
            )

            return {"success": True, "metadata": self.metadata}

        except Exception as e:
            return {"success": False, "error": f"PDF parsing error: {str(e)}"}

    def _parse_epub(self, file_path: str) -> Dict[str, Any]:
        """Parse ePub file using ebooklib"""
        if not EPUB_SUPPORTED:
            return {"success": False, "error": "ebooklib not installed. Run: pip install ebooklib beautifulsoup4"}

        try:
            book = epub.read_epub(file_path)

            # Extract metadata
            title = "Unknown Title"
            author = "Unknown Author"

            if book.get_metadata('DC', 'title'):
                title = book.get_metadata('DC', 'title')[0][0]
            if book.get_metadata('DC', 'creator'):
                author = book.get_metadata('DC', 'creator')[0][0]

            # Extract content from all items
            chapters = []
            full_text = ""
            chapter_num = 0

            for item in book.get_items():
                if item.get_type() == ebooklib.ITEM_DOCUMENT:
                    # Parse HTML content
                    soup = BeautifulSoup(item.get_content(), 'html.parser')
                    text = soup.get_text(separator='\n', strip=True)

                    if text.strip():
                        chapter_num += 1

                        # Try to extract chapter title
                        chapter_title = f"Chapter {chapter_num}"
                        h_tags = soup.find_all(['h1', 'h2', 'h3'])
                        if h_tags:
                            chapter_title = h_tags[0].get_text(strip=True) or chapter_title

                        chapters.append(Chapter(
                            number=chapter_num,
                            title=chapter_title,
                            content=text
                        ))

                        full_text += text + "\n"

            self.raw_text = full_text
            total_words = len(full_text.split())

            # If no chapters found, create single chapter
            if not chapters:
                chapters = [Chapter(
                    number=1,
                    title="Full Book",
                    content=full_text
                )]

            self.metadata = BookMetadata(
                title=title,
                author=author,
                total_pages=len(chapters),
                total_words=total_words,
                file_path=file_path,
                file_type="ePub",
                chapters=chapters
            )

            return {"success": True, "metadata": self.metadata}

        except Exception as e:
            return {"success": False, "error": f"ePub parsing error: {str(e)}"}

    def _detect_chapters(self, full_text: str, page_texts: List[str]) -> List[Chapter]:
        """Detect chapters in text using pattern matching"""
        chapters = []

        # Compile chapter patterns
        patterns = [re.compile(p, re.IGNORECASE | re.MULTILINE) for p in CHAPTER_PATTERNS]

        # Find all chapter markers
        chapter_markers = []
        lines = full_text.split('\n')

        for i, line in enumerate(lines):
            line_stripped = line.strip()
            if not line_stripped:
                continue

            for pattern in patterns:
                if pattern.match(line_stripped):
                    chapter_markers.append((i, line_stripped))
                    break

        # If no chapters detected, create single chapter
        if not chapter_markers:
            return [Chapter(
                number=1,
                title="Full Book",
                content=full_text,
                start_page=1,
                end_page=len(page_texts)
            )]

        # Create chapters from markers
        for idx, (line_num, title) in enumerate(chapter_markers):
            # Determine content range
            start = line_num
            end = chapter_markers[idx + 1][0] if idx + 1 < len(chapter_markers) else len(lines)

            content = '\n'.join(lines[start:end])

            chapters.append(Chapter(
                number=idx + 1,
                title=title,
                content=content,
                start_page=idx + 1,
                end_page=idx + 2
            ))

        return chapters

    def get_chapter(self, chapter_number: int) -> Optional[Chapter]:
        """Get a specific chapter by number"""
        if not self.metadata or not self.metadata.chapters:
            return None

        for chapter in self.metadata.chapters:
            if chapter.number == chapter_number:
                return chapter
        return None

    def get_all_text(self) -> str:
        """Get all text content"""
        return self.raw_text

    def cleanup(self):
        """Clean up temp files"""
        if self._temp_file and os.path.exists(self._temp_file):
            try:
                os.remove(self._temp_file)
            except:
                pass
            self._temp_file = None
