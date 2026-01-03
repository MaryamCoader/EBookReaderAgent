// EBookReaderAgent - JavaScript

// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const urlInput = document.getElementById('urlInput');
const loadUrlBtn = document.getElementById('loadUrlBtn');
const llmProvider = document.getElementById('llmProvider');

const welcomeScreen = document.getElementById('welcomeScreen');
const analysisPanel = document.getElementById('analysisPanel');
const bookInfoSection = document.getElementById('bookInfoSection');

const loadingOverlay = document.getElementById('loadingOverlay');
const loadingText = document.getElementById('loadingText');

const resultsArea = document.getElementById('resultsArea');
const resultsContent = document.getElementById('resultsContent');
const clearResultsBtn = document.getElementById('clearResultsBtn');
const downloadResultsBtn = document.getElementById('downloadResultsBtn');

// State
let currentResults = '';

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    checkStatus();
});

function setupEventListeners() {
    // File upload
    uploadArea.addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', handleFileUpload);

    // Drag and drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });
    uploadArea.addEventListener('drop', handleFileDrop);

    // URL upload
    loadUrlBtn.addEventListener('click', handleUrlLoad);

    // LLM provider change
    llmProvider.addEventListener('change', handleLLMChange);

    // Tabs
    document.querySelectorAll('.tab').forEach(tab => {
        tab.addEventListener('click', handleTabClick);
    });

    // Chapter controls
    document.getElementById('summarizeChapterBtn')?.addEventListener('click', summarizeSelectedChapter);
    document.getElementById('summarizeAllBtn')?.addEventListener('click', summarizeAllChapters);

    // Takeaways
    document.getElementById('getTakeawaysBtn')?.addEventListener('click', getTakeaways);

    // Quotes
    document.getElementById('getQuotesBtn')?.addEventListener('click', getQuotes);

    // Q&A
    document.getElementById('focusChapter')?.addEventListener('change', (e) => {
        document.getElementById('questionChapterSelect').disabled = !e.target.checked;
    });
    document.getElementById('askQuestionBtn')?.addEventListener('click', askQuestion);

    // Analysis
    document.getElementById('analyzeBtn')?.addEventListener('click', analyzeBook);

    // Results
    clearResultsBtn?.addEventListener('click', clearResults);
    downloadResultsBtn?.addEventListener('click', downloadResults);
}

// API Functions
async function checkStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();

        if (data.book_loaded) {
            showAnalysisPanel(data.book_info);
        }

        if (data.llm_provider) {
            llmProvider.value = data.llm_provider;
        }
    } catch (error) {
        console.error('Error checking status:', error);
    }
}

async function handleFileUpload(e) {
    const file = e.target.files[0];
    if (file) {
        await uploadFile(file);
    }
}

async function handleFileDrop(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');

    const file = e.dataTransfer.files[0];
    if (file) {
        await uploadFile(file);
    }
}

async function uploadFile(file) {
    showLoading('Uploading and parsing book...');

    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            showAnalysisPanel(data.info);
        } else {
            alert(data.detail || 'Failed to upload book');
        }
    } catch (error) {
        alert('Error uploading file: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function handleUrlLoad() {
    const url = urlInput.value.trim();
    if (!url) {
        alert('Please enter a URL');
        return;
    }

    showLoading('Downloading and parsing book...');

    try {
        const response = await fetch('/api/load-url', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url })
        });

        const data = await response.json();

        if (response.ok) {
            showAnalysisPanel(data.info);
        } else {
            alert(data.detail || 'Failed to load book from URL');
        }
    } catch (error) {
        alert('Error loading from URL: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function handleLLMChange() {
    const provider = llmProvider.value;

    try {
        const response = await fetch('/api/set-llm', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ provider })
        });

        if (!response.ok) {
            const data = await response.json();
            alert(data.detail || 'Failed to change LLM provider');
            // Revert selection
            checkStatus();
        }
    } catch (error) {
        alert('Error changing LLM provider: ' + error.message);
    }
}

function showAnalysisPanel(info) {
    welcomeScreen.style.display = 'none';
    analysisPanel.style.display = 'block';
    bookInfoSection.style.display = 'block';

    // Update book info
    document.getElementById('bookTitle').textContent = info.title;
    document.getElementById('bookAuthor').textContent = info.author;
    document.getElementById('bookType').textContent = info.file_type;
    document.getElementById('bookPages').textContent = info.total_pages;
    document.getElementById('bookWords').textContent = info.total_words.toLocaleString();
    document.getElementById('bookChapters').textContent = info.num_chapters;
    document.getElementById('bookReadingTime').textContent = info.reading_time;

    // Populate chapter selects
    const chapterSelect = document.getElementById('chapterSelect');
    const questionChapterSelect = document.getElementById('questionChapterSelect');

    chapterSelect.innerHTML = '<option value="">Select a chapter...</option>';
    questionChapterSelect.innerHTML = '<option value="">All chapters</option>';

    info.chapters.forEach(ch => {
        const option = `<option value="${ch.number}">Chapter ${ch.number}: ${ch.title}</option>`;
        chapterSelect.innerHTML += option;
        questionChapterSelect.innerHTML += option;
    });

    // Populate chapter list
    const chapterList = document.getElementById('chapterList');
    chapterList.innerHTML = info.chapters.map(ch => `
        <div class="chapter-item">
            <div class="chapter-info">
                <h4>Chapter ${ch.number}: ${ch.title}</h4>
                <p>${ch.word_count.toLocaleString()} words</p>
            </div>
            <button class="btn btn-small" onclick="summarizeChapter(${ch.number})">Summarize</button>
        </div>
    `).join('');
}

function handleTabClick(e) {
    const tabId = e.target.dataset.tab;

    // Update tab buttons
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    e.target.classList.add('active');

    // Update tab panes
    document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
    document.getElementById(tabId).classList.add('active');
}

// Analysis Functions
async function summarizeChapter(chapterNumber) {
    showLoading(`Summarizing chapter ${chapterNumber}...`);

    try {
        const response = await fetch('/api/summarize-chapter', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ chapter_number: chapterNumber })
        });

        const data = await response.json();

        if (response.ok) {
            showResults(`Chapter ${data.chapter_number}: ${data.chapter_title}\n\n${data.summary}`);
        } else {
            alert(data.detail || 'Failed to summarize chapter');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function summarizeSelectedChapter() {
    const chapterNumber = document.getElementById('chapterSelect').value;
    if (!chapterNumber) {
        alert('Please select a chapter');
        return;
    }
    await summarizeChapter(parseInt(chapterNumber));
}

async function summarizeAllChapters() {
    showLoading('Summarizing all chapters... (this may take a while)');

    try {
        const response = await fetch('/api/summarize-all', {
            method: 'POST'
        });

        const data = await response.json();

        if (response.ok) {
            let results = '';
            data.summaries.forEach(ch => {
                results += `\n${'='.repeat(50)}\n`;
                results += `Chapter ${ch.chapter_number}: ${ch.chapter_title}\n`;
                results += `${'='.repeat(50)}\n\n`;
                results += ch.summary || ch.error || 'No summary available';
                results += '\n\n';
            });
            showResults(results);
        } else {
            alert(data.detail || 'Failed to summarize chapters');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function getTakeaways() {
    const numTakeaways = parseInt(document.getElementById('numTakeaways').value);
    showLoading(`Extracting ${numTakeaways} key takeaways...`);

    try {
        const response = await fetch('/api/key-takeaways', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ num_takeaways: numTakeaways })
        });

        const data = await response.json();

        if (response.ok) {
            showResults(data.takeaways);
        } else {
            alert(data.detail || 'Failed to get takeaways');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function getQuotes() {
    const numQuotes = parseInt(document.getElementById('numQuotes').value);
    showLoading(`Extracting ${numQuotes} quotes...`);

    try {
        const response = await fetch('/api/get-quotes', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ num_quotes: numQuotes })
        });

        const data = await response.json();

        if (response.ok) {
            showResults(data.quotes);
        } else {
            alert(data.detail || 'Failed to get quotes');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function askQuestion() {
    const question = document.getElementById('questionInput').value.trim();
    if (!question) {
        alert('Please enter a question');
        return;
    }

    const focusChapter = document.getElementById('focusChapter').checked;
    const chapterNumber = focusChapter ?
        parseInt(document.getElementById('questionChapterSelect').value) || null : null;

    showLoading('Processing your question...');

    try {
        const response = await fetch('/api/ask-question', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                question: question,
                chapter_number: chapterNumber
            })
        });

        const data = await response.json();

        if (response.ok) {
            showResults(`Question: ${data.question}\n\nAnswer:\n${data.answer}`);
        } else {
            alert(data.detail || 'Failed to get answer');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function analyzeBook() {
    const includeSummaries = document.getElementById('includeSummaries').checked;
    const includeTakeaways = document.getElementById('includeTakeaways').checked;
    const includeQuotes = document.getElementById('includeQuotes').checked;

    showLoading('Performing full analysis... (this may take several minutes)');

    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                include_summaries: includeSummaries,
                include_takeaways: includeTakeaways,
                include_quotes: includeQuotes
            })
        });

        const data = await response.json();

        if (response.ok) {
            showResults(data.full_analysis);
        } else {
            alert(data.detail || 'Failed to analyze book');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        hideLoading();
    }
}

// UI Functions
function showLoading(text) {
    loadingText.textContent = text;
    loadingOverlay.style.display = 'flex';
}

function hideLoading() {
    loadingOverlay.style.display = 'none';
}

function showResults(content) {
    currentResults = content;
    resultsContent.textContent = content;
    resultsArea.style.display = 'block';
    resultsArea.scrollIntoView({ behavior: 'smooth' });
}

function clearResults() {
    currentResults = '';
    resultsContent.textContent = '';
    resultsArea.style.display = 'none';
}

function downloadResults() {
    if (!currentResults) return;

    const blob = new Blob([currentResults], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'ebook_analysis.txt';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}
