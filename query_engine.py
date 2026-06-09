"""
Query engine for RAG-based icebreaker generation
Handles fact generation and question answering
"""

import logging
from typing import Any

import config
from llama_index.core import VectorStoreIndex, PromptTemplate
from llm_interface import create_local_llm

logger = logging.getLogger(config.LOGGER_NAME)


def generate_initial_facts(index: VectorStoreIndex) -> str:
    """
    Generates 3 interesting facts about a person's career/education.

    These facts are perfect conversation starters for networking,
    interviews, or casual introductions.

    Process:
    1. Create an optimized LLM for fact generation
    2. Build a query engine from the indexed profile data
    3. Use a specialized prompt template for icebreaker facts
    4. Retrieve relevant profile information
    5. Generate personalized facts

    Args:
        index: VectorStoreIndex containing the LinkedIn profile data.

    Returns:
        String containing 3 interesting facts about the person.

    Example:
        index = process_profile_for_rag(profile)
        facts = generate_initial_facts(index)
        print(facts)
        # Output:
        # 1. Sarah has published 3 papers on neural architecture search
        # 2. She reduced inference latency by 60% at TechCorp
        # 3. She mentored 10+ junior engineers in her current role
    """
    try:
        logger.info("Generating initial facts...")

        # Create LLM optimized for fact generation
        # Lower temperature for focused, factual output
        llm = create_local_llm(
            temperature=0.0,  # Deterministic - facts should be consistent
            max_new_tokens=500  # Allow detailed response
        )

        # Create prompt template for fact generation
        facts_prompt = PromptTemplate(template=config.INITIAL_FACTS_TEMPLATE)

        # Create query engine from index
        # similarity_top_k controls how many relevant chunks are retrieved
        query_engine = index.as_query_engine(
            streaming=False,
            similarity_top_k=config.SIMILARITY_TOP_K,
            llm=llm,
            text_qa_template=facts_prompt
        )

        # Execute the query
        query_text = (
            "Provide three interesting facts about this person's career or education "
            "that would make great icebreakers for a networking conversation."
        )

        logger.info("Executing fact generation query...")
        response = query_engine.query(query_text)

        logger.info("Facts generated successfully")
        return response.response

    except Exception as e:
        logger.error(f"Error in generate_initial_facts: {e}")
        return "Failed to generate initial facts. Please try again."


def answer_user_question(index: VectorStoreIndex, user_query: str) -> Any:
    """
    Answers specific questions about the LinkedIn profile.

    This is the interactive Q&A component of the bot.
    The system retrieves relevant information from the indexed profile
    and uses the LLM to generate an answer grounded in that data.

    RAG Flow:
    1. Embed the user's question
    2. Retrieve most similar chunks from the index
    3. Create context string from retrieved chunks
    4. Format with question-answering prompt
    5. Send to LLM for response

    Args:
        index: VectorStoreIndex containing the LinkedIn profile data.
        user_query: The user's question about the person.

    Returns:
        Response object containing the answer.

    Example:
        index = process_profile_for_rag(profile)

        # Simple questions
        answer = answer_user_question(index, "What are their top skills?")

        # Detailed questions
        answer = answer_user_question(index, "Tell me about their work at TechCorp")

        # Unknown information
        answer = answer_user_question(index, "What's their favorite food?")
        # Response: "I don't have that information in the profile"
    """
    try:
        logger.info(f"Answering user question: {user_query}")

        # Create LLM optimized for question answering
        # Temperature = 0.0 for deterministic, accurate answers
        # Lower max_tokens for concise responses
        llm = create_local_llm(
            temperature=0.0,  # Deterministic - accuracy over creativity
            max_new_tokens=250  # Keep answers concise
        )

        # Create prompt template for question answering
        question_prompt = PromptTemplate(
            template=config.USER_QUESTION_TEMPLATE
        )

        # Create query engine from index
        query_engine = index.as_query_engine(
            streaming=False,
            similarity_top_k=config.SIMILARITY_TOP_K,
            llm=llm,
            text_qa_template=question_prompt
        )

        # Execute the query
        logger.info("Executing Q&A query...")
        answer = query_engine.query(user_query)

        logger.info("Question answered successfully")
        return answer

    except Exception as e:
        logger.error(f"Error in answer_user_question: {e}")
        return "Failed to answer the question. Please try again."


def get_source_context(index: VectorStoreIndex, query: str, top_k: int = 3) -> list:
    """
    Retrieves the source chunks used to answer a question.

    Useful for understanding what information the bot used
    to generate its response (explainability).

    Args:
        index: VectorStoreIndex to query.
        query: The query string.
        top_k: Number of top relevant chunks to retrieve.

    Returns:
        List of source text chunks.

    Example:
        sources = get_source_context(index, "What are their skills?")
        for i, source in enumerate(sources):
            print(f"Source {i+1}: {source[:100]}...")
    """
    try:
        logger.info(f"Retrieving source context for: {query}")

        # Create retriever
        retriever = index.as_retriever(similarity_top_k=top_k)

        # Retrieve relevant nodes
        source_nodes = retriever.retrieve(query)

        # Extract text from nodes
        sources = [node.node.get_text() for node in source_nodes]

        logger.info(f"Retrieved {len(sources)} source chunks")
        return sources

    except Exception as e:
        logger.error(f"Error retrieving source context: {e}")
        return []


def interactive_qa_session(index: VectorStoreIndex) -> None:
    """
    Starts an interactive Q&A session with the profile.

    Allows the user to ask multiple questions about the person
    in a conversational manner.

    Args:
        index: VectorStoreIndex containing the profile data.

    Example:
        index = process_profile_for_rag(profile)
        interactive_qa_session(index)

        # User can then ask:
        # > What are their top skills?
        # > Tell me about their education
        # > What companies have they worked at?
        # > quit
    """
    logger.info("Starting interactive Q&A session")

    print("\n" + "="*60)
    print("Interactive Q&A about this person")
    print("="*60)
    print("\nAsk any questions about the person's profile.")
    print("Type 'quit' or 'exit' to end the session.\n")

    while True:
        try:
            user_input = input("Your question: ").strip()

            if user_input.lower() in ['quit', 'exit', 'q']:
                logger.info("User ended Q&A session")
                print("\nSession ended. Thank you!")
                break

            if not user_input:
                print("Please enter a question.\n")
                continue

            # Get answer
            logger.info(f"Processing: {user_input}")
            answer = answer_user_question(index, user_input)

            print(f"\nAnswer: {answer.response}\n")
            print("-" * 60 + "\n")

        except KeyboardInterrupt:
            logger.info("Q&A session interrupted by user")
            print("\n\nSession interrupted.")
            break
        except Exception as e:
            logger.error(f"Error in Q&A session: {e}")
            print(f"Error: {e}\n")


if __name__ == "__main__":
    # Test script
    from data_extraction import extract_linkedin_profile
    from data_processing import process_profile_for_rag

    print("Testing query engine...\n")

    print("1. Setting up RAG pipeline...")
    profile = extract_linkedin_profile(use_mock=True)
    index = process_profile_for_rag(profile)

    if not index:
        print("   ✗ Failed to create index")
        exit(1)

    print("   ✓ RAG pipeline ready")

    print("\n2. Generating initial facts...")
    facts = generate_initial_facts(index)
    print(f"\nFacts:\n{facts}")

    print("\n3. Testing Q&A...")
    questions = [
        "What are their top skills?",
        "Where did they study?",
        "What companies have they worked at?"
    ]

    for question in questions:
        print(f"\nQ: {question}")
        answer = answer_user_question(index, question)
        print(f"A: {answer.response}")

    print("\n✓ Query engine tests complete!")
