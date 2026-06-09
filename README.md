# 🤖 AI Icebreaker Bot

Generate personalized conversation starters from LinkedIn profiles using local AI models.

**Adapted for local models:** Qwen2.5:7b (Ollama) + HuggingFace embeddings

## Features

✨ **No API Keys Required** - Everything runs locally  
⚡ **Fast Processing** - Real-time icebreaker generation  
🔒 **Privacy Focused** - All data stays on your machine  
📱 **Web Interface** - Easy-to-use Flask web application  
🎯 **Mock Data Ready** - Pre-loaded profiles for testing  
🔧 **Fully Customizable** - Adapt prompts, models, parameters  

## Tech Stack

| Component | Technology |
|-----------|-----------|
| **LLM** | Qwen2.5:7b via Ollama |
| **Embeddings** | HuggingFace (all-MiniLM-L6-v2) |
| **Framework** | LlamaIndex (RAG orchestration) |
| **Vector Store** | In-memory (during session) |
| **Web** | Flask + HTML/CSS/JavaScript |
| **Python** | 3.8+ |

## Quick Start

### Prerequisites

1. **Ollama** - Download from https://ollama.ai
   ```bash
   ollama pull qwen2.5
   ollama serve  # Start in background
   ```

2. **Python 3.8+** - Already installed on your machine

### Installation

1. **Clone/Navigate to the project:**
   ```bash
   cd c:/Ai\ Projects/icebreaker-bot
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

   First run will download:
   - HuggingFace embedding model (~22MB)
   - LlamaIndex libraries

### Running the Application

**Start Ollama (if not already running):**
```bash
ollama serve
# Ollama will be accessible at http://localhost:11434
```

**Start the Flask app:**
```bash
python app.py
```

**Open in browser:**
```
http://localhost:5000
```

## Usage

### Web Interface

#### 1. Enter Profile Information (3 Options)

**Option A: Fill in the Form (Recommended)**
- Enter name, headline, location, company
- Add bio/summary
- List work experience (one per line)
- List education (one per line)
- Add skills (comma-separated)
- Click "Load Profile"

Example format:
```
Name: Sarah Chen
Headline: Senior Machine Learning Engineer
Location: San Francisco, CA
Company: TechCorp
Summary: Passionate about building AI systems

Experience:
Senior ML Engineer at TechCorp (2022-present)
ML Engineer at DataFlow Inc (2019-2022)

Education:
MS Computer Science from Stanford University (2019)
BS Mathematics from UC Berkeley (2017)

Skills:
Python, Machine Learning, TensorFlow, System Design, Leadership
```

**Option B: Use Demo Profile**
- Select "Use Demo Profile (Mock Data)"
- Click "Load Demo Profile"
- Pre-loaded professional profile for testing

**Option C: Provide API Credentials** (if you have access)
- Provide LinkedIn URL + API key
- System fetches real profile data

#### 2. Generate Facts
- Click "Generate Interesting Facts"
- Get 3 personalized icebreaker facts
- Wait 3-5 seconds for LLM to process

#### 3. Ask Questions
- Type questions about the person
- Get answers grounded in their profile
- Examples:
  - "What are their top skills?"
  - "Tell me about their work at TechCorp"
  - "What's their educational background?"
  - "Describe their career progression"

### Command-Line Usage

```python
from data_extraction import extract_linkedin_profile
from data_processing import process_profile_for_rag
from query_engine import generate_initial_facts, answer_user_question

# Load profile
profile = extract_linkedin_profile(use_mock=True)

# Process for RAG
index = process_profile_for_rag(profile)

# Generate facts
facts = generate_initial_facts(index)
print(facts)

# Answer questions
answer = answer_user_question(index, "What are their top skills?")
print(answer.response)
```

### Testing Individual Modules

**Test LLM and Embeddings:**
```bash
python llm_interface.py
```

**Test Data Extraction:**
```bash
python data_extraction.py
```

**Test RAG Pipeline:**
```bash
python data_processing.py
```

**Test Query Engine:**
```bash
python query_engine.py
```

## Project Structure

```
icebreaker-bot/
├── config.py                    # Configuration & prompts
├── llm_interface.py             # Ollama + HuggingFace interface
├── data_extraction.py           # LinkedIn profile extraction
├── data_processing.py           # RAG pipeline (split → embed → index)
├── query_engine.py              # RAG query execution
├── app.py                       # Flask web application
├── requirements.txt             # Python dependencies
├── templates/
│   └── index.html              # Web interface
├── static/
│   ├── styles.css              # Styling
│   └── script.js               # Frontend logic
└── README.md                    # This file
```

## Configuration

Edit `config.py` to customize:

```python
# LLM Settings
OLLAMA_MODEL = "qwen2.5"              # Model to use
TEMPERATURE = 0.0                     # Deterministic (0.0-1.0)
MAX_NEW_TOKENS = 500                  # Response length

# Embeddings
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"  # Fast (384 dims)
# EMBEDDING_MODEL_NAME = "all-mpnet-base-v2"  # Higher quality (768 dims)

# RAG Parameters
CHUNK_SIZE = 500                      # Text chunk size
SIMILARITY_TOP_K = 6                  # Retrieve top 6 chunks

# Flask
FLASK_HOST = "0.0.0.0"
FLASK_PORT = 5000
```

## API Endpoints

### GET `/api/health`
Health check
```bash
curl http://localhost:5000/api/health
```

### POST `/api/load-profile`
Load and index a profile
```bash
curl -X POST http://localhost:5000/api/load-profile \
  -H "Content-Type: application/json" \
  -d '{"use_mock": true}'
```

### POST `/api/generate-facts`
Generate icebreaker facts
```bash
curl -X POST http://localhost:5000/api/generate-facts \
  -H "Content-Type: application/json"
```

### POST `/api/ask-question`
Answer a question about the profile
```bash
curl -X POST http://localhost:5000/api/ask-question \
  -H "Content-Type: application/json" \
  -d '{"question": "What are their top skills?"}'
```

### GET `/api/profile-info`
Get current profile information
```bash
curl http://localhost:5000/api/profile-info
```

## Performance Tips

### Speed Up Embeddings
- Use `all-MiniLM-L6-v2` (default, 384 dims, fast)
- Enable embedding cache: `USE_EMBEDDING_CACHE = True`

### Improve Quality
- Switch to `all-mpnet-base-v2` (768 dims, slower but better)
- Lower temperature for facts generation (0.0 = deterministic)

### Memory Management
- Reduce `CHUNK_SIZE` if running on low memory
- Clear browser cache between sessions

## Examples

### Example 1: Generate Icebreakers

```python
from data_extraction import extract_linkedin_profile
from data_processing import process_profile_for_rag
from query_engine import generate_initial_facts

# Load mock profile
profile = extract_linkedin_profile(use_mock=True)

# Process for RAG
index = process_profile_for_rag(profile)

# Generate facts
facts = generate_initial_facts(index)
print("Icebreaker Facts:")
print(facts)
```

### Example 2: Interactive Q&A

```python
from query_engine import interactive_qa_session

# Assumes profile is already loaded and indexed
interactive_qa_session(index)
```

### Example 3: Use Different Embedding Model

```python
from llm_interface import switch_embedding_model
from data_processing import create_vector_database

# Switch to higher quality embeddings
switch_embedding_model("all-mpnet-base-v2", 768)

# Re-create index with new embeddings
index = create_vector_database(nodes)
```

## Troubleshooting

### "Connection refused" error

**Problem:** Ollama server not running

**Solution:**
```bash
ollama serve  # Start Ollama in another terminal
```

### "Model not found: qwen2.5"

**Problem:** Model not downloaded

**Solution:**
```bash
ollama pull qwen2.5
ollama list  # Verify it's installed
```

### Slow responses

**Normal:** Qwen2.5:7b takes 2-5 seconds per response

**To speed up:**
- Use smaller embedding model
- Reduce `MAX_NEW_TOKENS`
- Close other applications

### Port 5000 already in use

**Solution:** Change port in `config.py`
```python
FLASK_PORT = 5001  # Or another available port
```

### Certificate errors with embeddings

**Solution:** If using proxy/VPN, disable SSL verification temporarily:
```python
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
```

## Model Options

### Language Models (via Ollama)

You can switch between different models:

```bash
# Currently using
ollama pull qwen2.5:7b

# Alternatives
ollama pull mistral           # Better reasoning
ollama pull neural-chat       # Chat optimized
ollama pull llama2:7b         # Meta's Llama 2
```

Then update `config.py`:
```python
OLLAMA_MODEL = "mistral"  # or any other model
```

### Embedding Models (HuggingFace)

Quality vs Speed tradeoff:

| Model | Dims | Speed | Quality | Size |
|-------|------|-------|---------|------|
| all-MiniLM-L6-v2 | 384 | ⚡⚡⚡ | ⭐⭐⭐ | 22MB |
| all-distilroberta-v1 | 768 | ⚡⚡⚡ | ⭐⭐⭐⭐ | 67MB |
| all-mpnet-base-v2 | 768 | ⚡⚡ | ⭐⭐⭐⭐⭐ | 438MB |

## Extending the Project

### Add Real LinkedIn Profile Fetching

```python
# Implement your own API integration in data_extraction.py
# Examples: Proxycurl (deprecated), RapidAPI, custom scraper
```

### Add Conversation Memory

```python
# Keep track of multi-turn conversations
from llama_index.core.memory import ChatMemoryBuffer
memory = ChatMemoryBuffer.from_defaults(token_limit=3900)
```

### Add Document Storage

```python
# Save and load indexes
index.storage_context.persist(persist_dir="./storage")
```

### Add Streaming Responses

```python
# Stream LLM output as it generates
query_engine = index.as_query_engine(streaming=True)
response = query_engine.query(query_text)
for chunk in response:
    print(chunk, end='', flush=True)
```

## Learning Resources

- [LlamaIndex Documentation](https://docs.llamaindex.ai/)
- [Ollama Documentation](https://github.com/ollama/ollama)
- [HuggingFace Embeddings](https://www.sbert.net/)
- [RAG Best Practices](https://docs.llamaindex.ai/en/stable/getting_started/concepts.html)

## License

MIT License - Free to use and modify

## Notes

- First run downloads embedding model (~22MB)
- Ollama must be running (`ollama serve`)
- No API keys needed for core functionality
- Fully works offline after models are downloaded
- Tested with Python 3.8+

## Contributing

Suggestions for improvements welcome!

- Report issues
- Add new features
- Improve documentation
- Optimize performance

## Future Enhancements

- [ ] Add conversation memory for multi-turn context
- [ ] Support multiple profiles simultaneously
- [ ] Add retrieval quality metrics
- [ ] Implement streaming responses
- [ ] Add user feedback loop
- [ ] Support more data sources (PDFs, web pages)
- [ ] Add Docker containerization
- [ ] Deploy to cloud (Heroku, AWS, etc.)

---

**Built with ❤️ for learning and prototyping**
