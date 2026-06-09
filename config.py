"""
Configuration for AI Icebreaker Bot
Adapted for local Qwen2.5:7b (Ollama) + HuggingFace embeddings
"""

import logging

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# =============================================================================
# LLM Configuration (Local Ollama)
# =============================================================================

# Ollama settings
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "qwen2.5"  # Using Qwen2.5:7b

# LLM generation parameters
TEMPERATURE = 0.0  # Deterministic for facts and Q&A
MAX_NEW_TOKENS = 500
MIN_NEW_TOKENS = 100
TOP_K = 50
TOP_P = 0.95
DECODING_METHOD = "sample"

# =============================================================================
# Embedding Configuration (HuggingFace - Local)
# =============================================================================

# HuggingFace embedding model
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"  # 384 dimensions, lightweight, fast
EMBEDDING_DIMENSIONS = 384

# Alternative higher quality models (uncomment to use):
# EMBEDDING_MODEL_NAME = "all-mpnet-base-v2"  # 768 dims, higher quality
# EMBEDDING_DIMENSIONS = 768

# =============================================================================
# RAG Pipeline Configuration
# =============================================================================

# Text splitting parameters
CHUNK_SIZE = 500  # Size of text chunks for embedding
CHUNK_OVERLAP = 100  # Overlap between chunks for context preservation

# Retrieval parameters
SIMILARITY_TOP_K = 6  # Number of similar chunks to retrieve

# =============================================================================
# Data Source Configuration
# =============================================================================

# Mock LinkedIn profile data
MOCK_DATA_URL = "https://raw.githubusercontent.com/ssadiqh/icebreaker-bot-data/main/sample_profile.json"

# Fallback mock data (in case URL fails)
FALLBACK_MOCK_PROFILE = {
    "name": "Sarah Chen",
    "headline": "Senior Machine Learning Engineer at TechCorp",
    "location": "San Francisco, CA",
    "summary": "Passionate about building scalable AI solutions and leading high-performing teams.",
    "experience": [
        {
            "title": "Senior ML Engineer",
            "company": "TechCorp",
            "duration": "2 years",
            "description": "Led the development of recommendation systems serving 50M+ users"
        },
        {
            "title": "ML Engineer",
            "company": "DataFlow Inc",
            "duration": "3 years",
            "description": "Built real-time data pipelines and predictive models"
        }
    ],
    "education": [
        {
            "school": "Stanford University",
            "degree": "M.S. Computer Science",
            "field": "Machine Learning",
            "year": 2018
        },
        {
            "school": "UC Berkeley",
            "degree": "B.S. Mathematics & Computer Science",
            "year": 2016
        }
    ],
    "skills": ["Machine Learning", "Python", "TensorFlow", "PyTorch", "Data Engineering", "Leadership"],
    "accomplishments": [
        "Published 3 papers on neural architecture search",
        "Mentored 10+ junior engineers",
        "Reduced inference latency by 60%"
    ]
}

# =============================================================================
# Prompt Templates
# =============================================================================

# Template for generating initial facts about a person
INITIAL_FACTS_TEMPLATE = """{context_str}

Based on the above LinkedIn profile information, provide exactly 3 interesting and specific facts about this person's career or education that would make great icebreakers for a networking conversation.

Format your response as:
1. [First fact about their professional experience or achievement]
2. [Second fact about their skills or education]
3. [Third fact about their unique background or accomplishments]

Keep each fact to 1-2 sentences and focus on details that would spark genuine conversation.
"""

# Template for answering user questions about the person
USER_QUESTION_TEMPLATE = """{context_str}

Based on the above LinkedIn profile information, answer the following question:

Question: {query_str}

Instructions:
- Answer based ONLY on the information provided in the profile
- If the information is not available in the profile, say "I don't have that information in the profile"
- Be specific and use details from the profile
- Keep your answer concise (2-3 sentences)
"""

# =============================================================================
# Application Settings
# =============================================================================

# Flask settings
FLASK_HOST = "0.0.0.0"
FLASK_PORT = 5000
FLASK_DEBUG = True

# Gradio settings (if using Gradio interface)
GRADIO_PORT = 7860
GRADIO_SHARE = False

# Cache settings
USE_EMBEDDING_CACHE = True
CACHE_DIR = "./embedding_cache"
INDEX_CACHE_DIR = "./index_cache"

# =============================================================================
# Logging
# =============================================================================

LOGGER_NAME = "icebreaker_bot"
LOG_LEVEL = logging.INFO
