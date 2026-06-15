# memory.py - REVISED AND CORRECTED

from langchain.memory import ConversationBufferMemory
from langchain_community.vectorstores import FAISS, Chroma
from sentence_transformers import SentenceTransformer

def get_memory():
    """
    Initializes a conversation buffer memory.
    """
    return ConversationBufferMemory(
        return_messages=True, 
        memory_key="chat_history", 
        output_key='answer'
    )

def get_raw_embeddings_model(model_name='all-MiniLM-L6-v2'):
    """
    This function returns the raw sentence-transformer model.
    It's not used in the main RAG flow but is kept here for potential other uses.
    """
    return SentenceTransformer(model_name)

def get_vector_store(embedding_function, documents=None, db_type="faiss"):
    """
    Creates a vector store from a list of documents.
    Args:
        embedding_function: The already initialized embedding function (e.g., SentenceTransformerEmbeddings).
        documents: A list of LangChain document objects.
        db_type: The type of vector database to use ('faiss' or 'chroma').
    """
    if db_type == "faiss":
        if documents:
            # Correct: Use the embedding_function object that was passed in directly.
            return FAISS.from_documents(documents, embedding_function)
        else:
            raise ValueError("No documents provided to create FAISS index.")
    
    elif db_type == "chroma":
        if documents:
            return Chroma.from_documents(documents, embedding_function=embedding_function)
        else:
            raise ValueError("No documents provided to create Chroma index.")
            
    else:
        raise ValueError(f"Unsupported db_type: {db_type}")