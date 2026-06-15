# ingest.py (Corrected with Text Splitter)

from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter

def load_and_split_pdf(file_path):
    """
    Loads a PDF and splits it into smaller, manageable chunks.
    This is crucial for performance and accuracy.
    """
    # 1. Load the PDF
    loader = PyPDFLoader(file_path)
    pages = loader.load()

    # 2. Split the loaded documents into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,  # The size of each chunk in characters
        chunk_overlap=100 # The overlap between chunks to maintain context
    )
    docs = text_splitter.split_documents(pages)
    
    return docs

# Note: We are no longer using the old load_pdf, load_csv, etc. functions.
# The new load_and_split_pdf is the primary function to be used.