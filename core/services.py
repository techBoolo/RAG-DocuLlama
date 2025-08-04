import fitz  # PyMuPDF
import logging
from typing import List, Generator
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings 
from langchain_chroma import Chroma
import time
from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate


EMBEDDING_MODEL_NAME = "nomic-embed-text" 
PERSIST_DIRECTORY = "./chroma_db"

# It's a good practice to set up a logger for service-level messages.
logger = logging.getLogger(__name__)

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extracts raw text content from a given PDF file.

    Args:
        pdf_path: The file path to the PDF document.

    Returns:
        A single string containing all the text from the PDF.
        Returns an empty string if the file cannot be processed.
    """
    try:
        document = fitz.open(pdf_path)
        full_text = []
        for page in document:
            full_text.append(page.get_text())
        
        logger.info(f"Successfully extracted text from {pdf_path}")
        return "\n".join(full_text)
    except FileNotFoundError:
        logger.error(f"Error: The file was not found at {pdf_path}")
        return ""
    except Exception as e:
        # Catches other potential errors from fitz, like corrupted files.
        logger.error(f"An unexpected error occurred while processing {pdf_path}: {e}")
        return ""
    
def chunk_text(text: str) -> List[Document]:
    """
    Splits a large string of text into smaller, semantically coherent chunks.

    Args:
        text: The full text content to be chunked.

    Returns:
        A list of LangChain Document objects, where each document is a chunk.
    """
    if not text:
        logger.warning("Attempted to chunk empty text. Returning empty list.")
        return []

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,  # The maximum size of each chunk (in characters)
        chunk_overlap=200, # The number of characters to overlap between chunks
        length_function=len,
        add_start_index=True, # Helpful for tracking chunk origins
    )
    
    # The 'create_documents' method handles splitting and wrapping in Document objects.
    chunks = text_splitter.create_documents([text])
    
    logger.info(f"Successfully split text into {len(chunks)} chunks.")
    
    return chunks

def create_and_store_embeddings(chunks: List[Document], document_id: str) -> None:
    """
    Creates vector embeddings from text chunks using a local Ollama model
    and stores them in ChromaDB.

    Args:
        chunks: A list of Document objects (the text chunks).
        document_id: A unique identifier for the document, used as the collection name.
    """
    # 1. Initialize the Ollama embedding model
    # LangChain will automatically connect to http://localhost:11434 by default.
    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL_NAME)

    # 2. Initialize ChromaDB - This part remains exactly the same!
    # The Chroma.from_documents method doesn't care where the embeddings come from,
    # as long as the 'embeddings' object can do the job.
    try:
        vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            collection_name=document_id,
            persist_directory=PERSIST_DIRECTORY
        )
        logger.info(f"Successfully created and stored embeddings using '{EMBEDDING_MODEL_NAME}' for document_id: {document_id}")
    except Exception as e:
        logger.error(f"An error occurred during embedding creation or storage with Ollama: {e}")

  # ... (all previous imports and functions remain) ...

def retrieve_relevant_chunks(question: str, document_id: str) -> List[Document]:
    """
    Retrieves the most relevant text chunks from ChromaDB for a given question.

    Args:
        question: The user's question.
        document_id: The ID of the document to search within.

    Returns:
        A list of the most relevant Document objects (chunks).
    """
    try:
        # 1. Initialize the same embedding model used for storage
        embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL_NAME)

        # 2. Initialize the Chroma client to connect to the existing persistent database
        vectorstore = Chroma(
            persist_directory=PERSIST_DIRECTORY,
            embedding_function=embeddings,
            collection_name=document_id
        )

        # 3. Perform a similarity search to find the most relevant chunks
        # k=4 means we retrieve the top 4 most similar chunks
        retrieved_chunks = vectorstore.similarity_search(question, k=4)
        
        logger.info(f"Retrieved {len(retrieved_chunks)} chunks for document_id: {document_id}")
        return retrieved_chunks
    except Exception as e:
        # This can happen if the collection does not exist
        logger.error(f"An error occurred during chunk retrieval: {e}")
        return []


def generator(question: str, context_chunks: List[Document]) -> str:
    """
    Generates an answer based on the retrieved context chunks.
    
    **PLACEHOLDER IMPLEMENTATION**: This function currently formats a prompt
    and returns it. It does not call a real LLM yet.

    Args:
        question: The original user question.
        context_chunks: A list of context chunks retrieved from the vector store.

    Returns:
        A formatted string that will eventually be sent to the LLM.
    """
    if not context_chunks:
        return "I cannot find an answer to that question in the selected document."

    # 1. Format the context chunks into a single string
    context_str = "\n\n---\n\n".join([chunk.page_content for chunk in context_chunks])

    # 2. Create the prompt using an f-string
    prompt = f"""
Use the following context to answer the question. If you cannot find the answer in the context, say "I cannot find an answer to that question in the selected document."

Context:
---
{context_str}
---

Question: {question}

Answer:
"""
    
    logger.info(f"Generated prompt for question: '{question}'")
    # 3. For now, simply return the formatted prompt
    return prompt

def generate_answer1(question: str, context_chunks: List[Document]) -> Generator[str, None, None]:
    """
    Generates a streaming answer based on the retrieved context chunks.

    **PLACEHOLDER IMPLEMENTATION**: This function currently simulates a streaming
    LLM by yielding words from a formatted prompt one by one.

    Args:
        question: The original user question.
        context_chunks: A list of context chunks retrieved from the vector store.

    Yields:
        A string chunk of the answer.
    """
    if not context_chunks:
        yield "I cannot find an answer to that question in the selected document."
        return

    # Format the context chunks into a single string
    context_str = "\n\n---\n\n".join([chunk.page_content for chunk in context_chunks])

    # Create the prompt
    prompt = f"""
Use the following context to answer the question. If you cannot find the answer in the context, say "I cannot find an answer to that question in the selected document."

Context:
---
{context_str}
---

Question: {question}

Answer:
"""
    
    # --- SIMULATE STREAMING ---
    # In the final version, this loop will be replaced by the LLM's streaming output.
    for word in prompt.split():
        yield word + " "
        time.sleep(0.02)

def generate_answer(question: str, context_chunks: List[Document]) -> Generator[str, None, None]:
    """
    Generates a streaming answer using a local Llama 3 model via Ollama.

    Args:
        question: The original user question.
        context_chunks: A list of context chunks retrieved from the vector store.

    Yields:
        A string chunk of the answer generated by the LLM.
    """
    if not context_chunks:
        yield "I cannot find an answer to that question in the selected document."
        return

    # 1. Create a prompt template
    prompt_template = ChatPromptTemplate.from_template(
        """
Use only the following context to answer the question. Your answer should be concise and directly address the question. If you cannot find the answer in the context, say "I cannot find an answer to that question in the selected document." Do not add any preamble or extra explanation.

Context:
---
{context}
---

Question: {question}
"""
    )
    
    # 2. Instantiate the Ollama LLM with the desired model
    # Make sure 'llama3' is pulled in your Ollama instance
    llm = OllamaLLM(model="llama3")

    # 3. Create the LangChain Expression Language (LCEL) chain
    # This pipes the components together: prompt -> llm
    chain = prompt_template | llm

    # 4. Format the context and stream the response
    context_str = "\n\n---\n\n".join([chunk.page_content for chunk in context_chunks])
    
    # The .stream() method of the chain returns a generator that we can yield from
    try:
        yield from chain.stream({"context": context_str, "question": question})
    except Exception as e:
        logger.error(f"Error while streaming from LLM: {e}")
        yield "An error occurred while communicating with the language model."