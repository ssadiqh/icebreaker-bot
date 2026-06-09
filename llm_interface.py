"""
Interface to local LLM and embedding models
Uses Ollama for LLM (Qwen2.5:7b) and HuggingFace for embeddings
"""

import logging
from typing import Optional
import config
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

logger = logging.getLogger(config.LOGGER_NAME)


def create_local_llm(
    temperature: float = config.TEMPERATURE,
    max_new_tokens: int = config.MAX_NEW_TOKENS,
) -> Ollama:
    """
    Creates a local Ollama LLM instance for generating responses.

    Uses Qwen2.5:7b model running on localhost:11434

    Args:
        temperature: Temperature for controlling randomness (0.0 to 1.0).
                    Lower values = more deterministic
                    Higher values = more creative
        max_new_tokens: Maximum number of tokens to generate in response.

    Returns:
        Ollama LLM instance configured with specified parameters.

    Raises:
        ConnectionError: If Ollama server is not running on localhost:11434
    """
    try:
        logger.info(f"Creating Ollama LLM: {config.OLLAMA_MODEL}")

        ollama_llm = Ollama(
            model=config.OLLAMA_MODEL,
            base_url=config.OLLAMA_BASE_URL,
            temperature=temperature,
            num_predict=max_new_tokens,  # num_predict is Ollama's parameter for max tokens
        )

        logger.info(
            f"Created Ollama LLM: {config.OLLAMA_MODEL} "
            f"(temperature={temperature}, max_tokens={max_new_tokens})"
        )
        return ollama_llm

    except Exception as e:
        logger.error(f"Error creating Ollama LLM: {e}")
        raise ConnectionError(
            f"Failed to connect to Ollama server at {config.OLLAMA_BASE_URL}. "
            f"Make sure Ollama is running: 'ollama serve'"
        ) from e


def create_local_embedding() -> HuggingFaceEmbedding:
    """
    Creates a HuggingFace embedding model for text vectorization.

    Uses sentence-transformers all-MiniLM-L6-v2 by default.
    This model converts text chunks into 384-dimensional vectors
    for semantic similarity search.

    Returns:
        HuggingFaceEmbedding instance.

    Note:
        First run will download the embedding model (~22MB for MiniLM)
        The model is cached for subsequent runs.
    """
    try:
        logger.info(f"Creating HuggingFace embedding model: {config.EMBEDDING_MODEL_NAME}")

        embedding_model = HuggingFaceEmbedding(
            model_name=config.EMBEDDING_MODEL_NAME,
            cache_folder=config.CACHE_DIR if config.USE_EMBEDDING_CACHE else None,
        )

        logger.info(
            f"Created HuggingFace embedding model: {config.EMBEDDING_MODEL_NAME} "
            f"({config.EMBEDDING_DIMENSIONS} dimensions)"
        )
        return embedding_model

    except Exception as e:
        logger.error(f"Error creating embedding model: {e}")
        raise


def switch_llm_model(new_model_name: str) -> None:
    """
    Dynamically switch to a different Ollama model.

    Allows experimentation with different models available in Ollama.
    Common alternatives:
    - "mistral" (7B, better reasoning)
    - "neural-chat" (7B, optimized for chat)
    - "dolphin-mixtral" (8x7B, higher quality)

    Args:
        new_model_name: Name of the model to switch to.
                       Model must be available in Ollama (ollama list)

    Example:
        switch_llm_model("mistral")
        llm = create_local_llm()  # Will now use Mistral
    """
    config.OLLAMA_MODEL = new_model_name
    logger.info(f"Switched Ollama model to: {new_model_name}")


def switch_embedding_model(new_embedding_name: str, new_dimensions: int = 384) -> None:
    """
    Switch to a different HuggingFace embedding model.

    Available options:
    - "all-MiniLM-L6-v2" (384 dims, fast, default)
    - "all-distilroberta-v1" (768 dims, balanced)
    - "all-mpnet-base-v2" (768 dims, high quality)

    Args:
        new_embedding_name: Name of the HuggingFace embedding model.
        new_dimensions: Dimensionality of the embedding vectors.

    Example:
        switch_embedding_model("all-mpnet-base-v2", 768)
        embedding = create_local_embedding()
    """
    config.EMBEDDING_MODEL_NAME = new_embedding_name
    config.EMBEDDING_DIMENSIONS = new_dimensions
    logger.info(
        f"Switched embedding model to: {new_embedding_name} "
        f"({new_dimensions} dimensions)"
    )


def check_ollama_connection() -> bool:
    """
    Checks if Ollama server is running and accessible.

    Returns:
        True if Ollama is accessible, False otherwise.
    """
    try:
        import requests
        response = requests.get(f"{config.OLLAMA_BASE_URL}/api/tags", timeout=2)
        return response.status_code == 200
    except Exception as e:
        logger.warning(f"Ollama connection check failed: {e}")
        return False


def list_available_models() -> dict:
    """
    Lists all models available in Ollama.

    Returns:
        Dictionary with model information if connection successful,
        empty dict otherwise.
    """
    try:
        import requests
        response = requests.get(f"{config.OLLAMA_BASE_URL}/api/tags", timeout=5)
        if response.status_code == 200:
            return response.json()
        else:
            logger.error(f"Failed to list models: {response.status_code}")
            return {}
    except Exception as e:
        logger.error(f"Error listing models: {e}")
        return {}


if __name__ == "__main__":
    # Test script to verify local models are working
    print("Testing local LLM and embedding models...\n")

    # Check Ollama connection
    print("1. Checking Ollama connection...")
    if check_ollama_connection():
        print("   ✓ Ollama is running and accessible")
    else:
        print("   ✗ Ollama is not running. Start it with: ollama serve")
        exit(1)

    # Test LLM
    print("\n2. Testing LLM (Qwen2.5:7b)...")
    try:
        llm = create_local_llm()
        response = llm.complete("What is machine learning?")
        print(f"   ✓ LLM working: {str(response)[:100]}...")
    except Exception as e:
        print(f"   ✗ LLM error: {e}")

    # Test embeddings
    print("\n3. Testing embeddings (HuggingFace)...")
    try:
        embedding = create_local_embedding()
        vec = embedding.get_text_embedding("Hello, this is a test.")
        print(f"   ✓ Embeddings working ({len(vec)} dimensions)")
    except Exception as e:
        print(f"   ✗ Embedding error: {e}")

    print("\n✓ All systems ready!")
