"""
Data processing module for RAG pipeline
Handles splitting, embedding, and indexing of LinkedIn profile data
"""

import json
import logging
from typing import Dict, Any, List, Optional

import config
from llama_index.core import Document, VectorStoreIndex
from llama_index.core.text_splitter import SentenceSplitter
from llm_interface import create_local_embedding

logger = logging.getLogger(config.LOGGER_NAME)


def split_profile_data(profile_data: Dict[str, Any]) -> List:
    """
    Splits LinkedIn profile data into manageable chunks (nodes).

    The RAG system works better with smaller chunks:
    - Easier to find relevant information
    - Better context for embedding
    - Reduces token usage in LLM calls

    Chunks are created with overlap to preserve context at boundaries.

    Args:
        profile_data: LinkedIn profile dictionary.

    Returns:
        List of Document nodes (chunks).

    Example:
        profile = {"name": "John", "experience": [...]}
        nodes = split_profile_data(profile)
        print(f"Created {len(nodes)} nodes")
    """
    try:
        logger.info("Splitting profile data into chunks...")

        # Convert profile data to JSON string
        profile_json = json.dumps(profile_data, indent=2)

        # Create a Document from the JSON string
        document = Document(text=profile_json)

        # Split the document into nodes using SentenceSplitter
        # This respects sentence boundaries for better semantic chunking
        splitter = SentenceSplitter(
            chunk_size=config.CHUNK_SIZE,
            chunk_overlap=config.CHUNK_OVERLAP
        )
        nodes = splitter.get_nodes_from_documents([document])

        logger.info(f"Created {len(nodes)} nodes from profile data")
        logger.debug(f"Node sizes: min={min(len(n.text) for n in nodes)}, "
                    f"max={max(len(n.text) for n in nodes)}")

        return nodes

    except Exception as e:
        logger.error(f"Error splitting profile data: {e}")
        return []


def create_vector_database(nodes: List) -> Optional[VectorStoreIndex]:
    """
    Creates a vector database (index) from document nodes.

    This is the core of the RAG system. Each node is converted to
    a vector embedding, and these vectors are stored in an index
    for fast similarity search.

    Process:
    1. Get embedding model (HuggingFace)
    2. Convert each node to a vector
    3. Create searchable index
    4. Return index for querying

    Args:
        nodes: List of Document nodes from splitting.

    Returns:
        VectorStoreIndex for semantic search, or None if creation fails.

    Example:
        nodes = split_profile_data(profile)
        index = create_vector_database(nodes)
        if index:
            print("Index created successfully")
    """
    try:
        if not nodes:
            logger.warning("No nodes provided to create vector database")
            return None

        logger.info("Creating vector database...")

        # Get embedding model (HuggingFace - local)
        embedding_model = create_local_embedding()

        # Create VectorStoreIndex from nodes
        # This embeds each node and stores them for semantic search
        index = VectorStoreIndex(
            nodes=nodes,
            embed_model=embedding_model,
            show_progress=True
        )

        logger.info("Vector database created successfully")
        logger.info(f"Index contains {len(nodes)} nodes")

        return index

    except Exception as e:
        logger.error(f"Error creating vector database: {e}")
        return None


def verify_embeddings(index: VectorStoreIndex) -> bool:
    """
    Verifies that all nodes have been properly embedded.

    This is a quality check to ensure the indexing process
    completed successfully and all vectors were created.

    Args:
        index: VectorStoreIndex to verify.

    Returns:
        True if all embeddings are valid, False otherwise.
    """
    try:
        if not index:
            logger.warning("Index is None, cannot verify embeddings")
            return False

        logger.info("Verifying embeddings...")

        # Get the vector store from the index
        vector_store = index._storage_context.vector_store
        node_ids = list(index.index_struct.nodes_dict.keys())

        if not node_ids:
            logger.warning("No nodes found in index")
            return False

        missing_embeddings = False

        for node_id in node_ids:
            embedding = vector_store.get(node_id)
            if embedding is None:
                logger.warning(f"Node {node_id} has missing embedding")
                missing_embeddings = True
            else:
                logger.debug(f"Node {node_id} has valid embedding")

        if missing_embeddings:
            logger.warning("Some nodes are missing embeddings")
            return False
        else:
            logger.info("✓ All embeddings verified successfully")
            return True

    except Exception as e:
        logger.error(f"Error verifying embeddings: {e}")
        return False


def process_profile_for_rag(profile_data: Dict[str, Any]) -> Optional[VectorStoreIndex]:
    """
    Complete RAG pipeline: Load → Split → Embed → Index

    This is the main entry point for processing a LinkedIn profile
    for use in the RAG system.

    Args:
        profile_data: LinkedIn profile dictionary.

    Returns:
        VectorStoreIndex ready for querying, or None if process fails.

    Example:
        profile = extract_linkedin_profile(use_mock=True)
        index = process_profile_for_rag(profile)

        if index:
            # Ready to use for generating facts and answering questions
            facts = generate_initial_facts(index)
    """
    try:
        logger.info("Starting RAG pipeline...")

        # Stage 1: Split
        logger.info("Stage 1: Splitting profile data...")
        nodes = split_profile_data(profile_data)

        if not nodes:
            logger.error("Failed to split profile data")
            return None

        # Stage 2: Embed & Index
        logger.info("Stage 2: Creating vector database...")
        index = create_vector_database(nodes)

        if not index:
            logger.error("Failed to create vector database")
            return None

        # Stage 3: Verify
        logger.info("Stage 3: Verifying embeddings...")
        if not verify_embeddings(index):
            logger.warning("Embedding verification failed, but continuing...")

        logger.info("✓ RAG pipeline completed successfully")
        return index

    except Exception as e:
        logger.error(f"Error in RAG pipeline: {e}")
        return None


def get_index_statistics(index: VectorStoreIndex) -> Dict[str, Any]:
    """
    Returns statistics about the created index.

    Useful for understanding the structure of your data.

    Args:
        index: VectorStoreIndex to analyze.

    Returns:
        Dictionary with index statistics.
    """
    try:
        if not index:
            return {}

        node_ids = list(index.index_struct.nodes_dict.keys())
        vector_store = index._storage_context.vector_store

        stats = {
            "total_nodes": len(node_ids),
            "embedding_dimension": config.EMBEDDING_DIMENSIONS,
            "embedding_model": config.EMBEDDING_MODEL_NAME,
            "chunk_size": config.CHUNK_SIZE,
            "chunk_overlap": config.CHUNK_OVERLAP,
            "retrieval_top_k": config.SIMILARITY_TOP_K,
        }

        logger.info(f"Index statistics: {stats}")
        return stats

    except Exception as e:
        logger.error(f"Error getting index statistics: {e}")
        return {}


if __name__ == "__main__":
    # Test script
    from data_extraction import extract_linkedin_profile

    print("Testing RAG pipeline...\n")

    print("1. Extracting profile...")
    profile = extract_linkedin_profile(use_mock=True)
    print(f"   Profile: {profile.get('name', 'Unknown')}")

    print("\n2. Processing for RAG...")
    index = process_profile_for_rag(profile)

    if index:
        print("   ✓ RAG pipeline successful")

        print("\n3. Index statistics...")
        stats = get_index_statistics(index)
        for key, value in stats.items():
            print(f"   {key}: {value}")
    else:
        print("   ✗ RAG pipeline failed")

    print("\n✓ Data processing tests complete!")
