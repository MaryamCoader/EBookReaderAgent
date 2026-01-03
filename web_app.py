"""
EBookReaderAgent - FastAPI Web Application
REST API and web interface for book analysis
"""
import os
import json
from typing import Optional
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from fastapi.responses import JSONResponse, HTMLResponse
from pydantic import BaseModel

from agent import EBookReaderAgent
from config import UPLOAD_FOLDER, MAX_FILE_SIZE, ALLOWED_EXTENSIONS

# Create FastAPI app
app = FastAPI(
    title="EBookReaderAgent API",
    description="AI-powered eBook reader and analyzer",
    version="1.0.0"
)

# Create directories
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs("static", exist_ok=True)
os.makedirs("templates", exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# Global agent instance
agent: Optional[EBookReaderAgent] = None
current_llm = "gemini"


# Pydantic models
class ChapterRequest(BaseModel):
    chapter_number: int


class QuestionRequest(BaseModel):
    question: str
    chapter_number: Optional[int] = None


class TakeawaysRequest(BaseModel):
    num_takeaways: int = 10


class QuotesRequest(BaseModel):
    num_quotes: int = 10


class AnalyzeRequest(BaseModel):
    include_summaries: bool = True
    include_takeaways: bool = True
    include_quotes: bool = True


class LLMRequest(BaseModel):
    provider: str


class URLRequest(BaseModel):
    url: str


# Routes
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main web interface"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api/status")
async def get_status():
    """Get current status"""
    global agent, current_llm

    if agent and agent.book_loaded:
        info = agent.get_book_info()
        return {
            "status": "ready",
            "book_loaded": True,
            "book_info": info.get('info') if info.get('success') else None,
            "llm_provider": current_llm
        }

    return {
        "status": "waiting",
        "book_loaded": False,
        "llm_provider": current_llm
    }


@app.post("/api/upload")
async def upload_book(file: UploadFile = File(...)):
    """Upload and parse a book file"""
    global agent

    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Save file
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    content = await file.read()

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Max size: {MAX_FILE_SIZE // (1024*1024)}MB"
        )

    with open(file_path, 'wb') as f:
        f.write(content)

    # Load book
    try:
        agent = EBookReaderAgent(llm_provider=current_llm)
        result = agent.load_book(file_path)

        if result['success']:
            info = agent.get_book_info()
            return {
                "success": True,
                "message": "Book loaded successfully",
                "info": info.get('info') if info.get('success') else None
            }
        else:
            raise HTTPException(status_code=400, detail=result['error'])

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/load-url")
async def load_from_url(request: URLRequest):
    """Load book from URL"""
    global agent

    try:
        agent = EBookReaderAgent(llm_provider=current_llm)
        result = agent.load_book(request.url)

        if result['success']:
            info = agent.get_book_info()
            return {
                "success": True,
                "message": "Book loaded successfully",
                "info": info.get('info') if info.get('success') else None
            }
        else:
            raise HTTPException(status_code=400, detail=result['error'])

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/book-info")
async def get_book_info():
    """Get book information"""
    global agent

    if not agent or not agent.book_loaded:
        raise HTTPException(status_code=400, detail="No book loaded")

    result = agent.get_book_info()
    if result['success']:
        return result['info']
    else:
        raise HTTPException(status_code=400, detail=result.get('error', 'Unknown error'))


@app.post("/api/summarize-chapter")
async def summarize_chapter(request: ChapterRequest):
    """Summarize a specific chapter"""
    global agent

    if not agent or not agent.book_loaded:
        raise HTTPException(status_code=400, detail="No book loaded")

    result = agent.summarize_chapter(request.chapter_number)
    if result.success:
        return result.data
    else:
        raise HTTPException(status_code=400, detail=result.error)


@app.post("/api/summarize-all")
async def summarize_all_chapters():
    """Summarize all chapters"""
    global agent

    if not agent or not agent.book_loaded:
        raise HTTPException(status_code=400, detail="No book loaded")

    result = agent.summarize_all_chapters()
    if result.success:
        return {"summaries": result.data}
    else:
        raise HTTPException(status_code=400, detail=result.error)


@app.post("/api/key-takeaways")
async def get_key_takeaways(request: TakeawaysRequest):
    """Get key takeaways"""
    global agent

    if not agent or not agent.book_loaded:
        raise HTTPException(status_code=400, detail="No book loaded")

    result = agent.get_key_takeaways(request.num_takeaways)
    if result.success:
        return result.data
    else:
        raise HTTPException(status_code=400, detail=result.error)


@app.post("/api/ask-question")
async def ask_question(request: QuestionRequest):
    """Ask a question about the book"""
    global agent

    if not agent or not agent.book_loaded:
        raise HTTPException(status_code=400, detail="No book loaded")

    result = agent.ask_question(request.question, request.chapter_number)
    if result.success:
        return result.data
    else:
        raise HTTPException(status_code=400, detail=result.error)


@app.post("/api/get-quotes")
async def get_quotes(request: QuotesRequest):
    """Extract important quotes"""
    global agent

    if not agent or not agent.book_loaded:
        raise HTTPException(status_code=400, detail="No book loaded")

    result = agent.get_important_quotes(request.num_quotes)
    if result.success:
        return result.data
    else:
        raise HTTPException(status_code=400, detail=result.error)


@app.post("/api/analyze")
async def analyze_book(request: AnalyzeRequest):
    """Full book analysis"""
    global agent

    if not agent or not agent.book_loaded:
        raise HTTPException(status_code=400, detail="No book loaded")

    result = agent.analyze_book(
        include_summaries=request.include_summaries,
        include_takeaways=request.include_takeaways,
        include_quotes=request.include_quotes
    )
    if result.success:
        return result.data
    else:
        raise HTTPException(status_code=400, detail=result.error)


@app.post("/api/set-llm")
async def set_llm(request: LLMRequest):
    """Switch LLM provider"""
    global agent, current_llm

    if request.provider not in ['gemini', 'openai']:
        raise HTTPException(status_code=400, detail="Invalid provider. Use 'gemini' or 'openai'")

    current_llm = request.provider

    if agent:
        try:
            agent.set_llm_provider(request.provider)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

    return {"success": True, "provider": current_llm}


# Run with uvicorn
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
