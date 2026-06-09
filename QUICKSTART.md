# Quick Start Guide

Get the AI Icebreaker Bot running in 5 minutes.

## Prerequisites Checklist

- [ ] Ollama installed (https://ollama.ai)
- [ ] Qwen2.5 downloaded: `ollama pull qwen2.5`
- [ ] Python 3.8+ installed
- [ ] Git installed

## Step 1: Start Ollama

Open a terminal/PowerShell and run:

```bash
ollama serve
```

You should see: `Listening on 127.0.0.1:11434`

Keep this terminal open (Ollama must stay running).

## Step 2: Navigate to Project

```bash
cd c:/Ai\ Projects/icebreaker-bot
```

Or in PowerShell:
```powershell
cd "C:\Ai Projects\icebreaker-bot"
```

## Step 3: Create Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
venv\Scripts\activate.bat
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

## Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

This will download:
- LlamaIndex (RAG framework)
- Ollama LLM connector
- HuggingFace embeddings
- Flask (web framework)
- Plus dependencies

**Takes 2-5 minutes on first run**

## Step 5: Start Flask App

```bash
python app.py
```

You should see:
```
 * Running on http://0.0.0.0:5000
 * Debug mode: on
```

## Step 6: Open Web Interface

Go to: **http://localhost:5000**

You'll see the icebreaker bot interface.

## Step 7: Use the Bot

### Option A: Fill in the Form (Recommended)

1. **Enter Profile Information**
   - Fill in the form fields:
     - Name, job title, location, company
     - Summary/bio
     - Work experience (one per line)
     - Education (one per line)
     - Skills (comma-separated)
   - Click "Load Profile"

Example:
```
Name: Sarah Chen
Headline: Senior Engineer at Google
Location: San Francisco
Company: Google
Summary: 10 years building AI systems

Experience:
Senior Engineer at Google (2020-present)
Engineer at Facebook (2018-2020)

Education:
BS Computer Science from Stanford (2018)

Skills: Python, ML, System Design, Leadership
```

### Option B: Use Demo Profile

1. **Select "Use Demo Profile"**
2. **Click "Load Demo Profile"**
3. Pre-loaded sample for testing

### After Loading (Either Option)

2. **Click "Generate Interesting Facts"**
   - Wait 3-5 seconds
   - Gets 3 personalized icebreaker facts

3. **Ask Questions**
   - Type: "What are their top skills?"
   - Type: "Tell me about their work experience"
   - Get answers grounded in the profile

## Done! 🎉

You now have a working AI Icebreaker Bot running entirely on your local machine.

---

## Verify Everything Works

### Check 1: Ollama is Running

```bash
curl http://localhost:11434/api/tags
```

Should return: `{"models":[...]}`

### Check 2: Test LLM & Embeddings

```bash
python llm_interface.py
```

Should show: `✓ All systems ready!`

### Check 3: Test Full Pipeline

```bash
python query_engine.py
```

Should generate facts and answer questions.

---

## Troubleshooting

### "Connection refused" error

**Problem:** Ollama not running

**Fix:**
```bash
ollama serve  # In a separate terminal
```

### "Model not found: qwen2.5"

**Problem:** Model not downloaded

**Fix:**
```bash
ollama pull qwen2.5
```

### Port 5000 already in use

**Problem:** Another app using port 5000

**Fix:** Edit `config.py` and change:
```python
FLASK_PORT = 5001
```

Then restart: `python app.py`

### Slow responses (5-10 seconds)

**Normal behavior:** Qwen2.5:7b takes 2-5 seconds per response.

To speed up:
- Close other apps
- Use GPU if available
- Reduce `MAX_NEW_TOKENS` in config.py

---

## Next Steps

### Try Different Models

Switch embedding model for better quality (slower):

In `config.py`:
```python
EMBEDDING_MODEL_NAME = "all-mpnet-base-v2"  # Better but slower
```

### Load Real Profiles

Select "Use Real LinkedIn Profile" in the web interface:
- Provide LinkedIn URL
- Provide API key (from Proxycurl or alternative)

### Ask More Questions

Try these:
- "What companies have they worked at?"
- "Summarize their education"
- "What are their key accomplishments?"
- "Tell me about their career progression"

### Run Command-Line Version

```python
from data_extraction import extract_linkedin_profile
from data_processing import process_profile_for_rag
from query_engine import generate_initial_facts, interactive_qa_session

# Load and process
profile = extract_linkedin_profile(use_mock=True)
index = process_profile_for_rag(profile)

# Generate facts
print(generate_initial_facts(index))

# Interactive Q&A
interactive_qa_session(index)
```

---

## Directory Structure

```
icebreaker-bot/
├── config.py              ← Configuration (edit here)
├── app.py                 ← Flask app (run this)
├── llm_interface.py       ← LLM setup
├── data_extraction.py     ← Load profiles
├── data_processing.py     ← RAG pipeline
├── query_engine.py        ← Generate responses
├── templates/index.html   ← Web interface
├── static/                ← CSS, JavaScript
└── requirements.txt       ← Dependencies
```

---

## Tips for Best Results

1. **Keep Ollama running in background**
   - Don't close the Ollama terminal
   - It needs to stay open for the bot to work

2. **Use mock data first**
   - Test everything with mock profiles
   - Then try real LinkedIn profiles

3. **Lower temperature for facts**
   - More accurate, less creative
   - Good for information extraction

4. **Clear browser cache if things are slow**
   - Hard refresh: `Ctrl+Shift+R`

5. **Check logs for debugging**
   - Flask app prints detailed logs
   - Look for error messages if something fails

---

## Common Questions

**Q: Do I need an API key?**
A: No! Use mock data. The bot works 100% locally.

**Q: Will it work without internet?**
A: Yes, after first download of embedding model.

**Q: Can I use a different LLM?**
A: Yes! Use `ollama pull <model>` and update config.py.

**Q: Is it fast?**
A: Qwen2.5:7b takes 2-5 seconds per response on CPU. GPU will be faster.

**Q: Can I deploy this?**
A: Yes! The Flask app can be deployed to any server.

---

## Still Stuck?

1. Check README.md for detailed documentation
2. Run test scripts: `python llm_interface.py`
3. Check Flask console for error messages
4. Verify Ollama is running: `ollama list`

---

**Happy icebreaking! 🚀**
