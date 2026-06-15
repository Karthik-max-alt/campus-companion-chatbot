import os
import logging
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from llm_setup import get_llm
from memory import get_vector_store
from translation import translate_text
from ingest import load_and_split_pdf
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferWindowMemory
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain.prompts import PromptTemplate
from langchain.retrievers.multi_query import MultiQueryRetriever
from uuid import uuid4

# --- Stable Logging Configuration ---
logging.basicConfig(level=logging.INFO, filename='chatbot_interactions.log', filemode='a',
                    format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

load_dotenv()
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

session_memories = {}
vector_store = None

LISH_LANG_MAP = {
    "hi-en": "Hinglish", "bn-en": "Banglish", "te-en": "Teluglish",
    "or-en": "Odilish", "mwr-en": "Marwarlish", "as-en": "Assamlish",
}
LANGUAGE_DETAILS = {
    "or-en": {"name": "Odia", "native_chars": "ଅ, ଆ, ଇ, ଈ", "example": "Kemiti achha?"},
    "hi-en": {"name": "Hindi", "native_chars": "अ, आ, इ, ई", "example": "Kaise ho?"},
    "bn-en": {"name": "Bengali", "native_chars": "অ, আ, 이, ঈ", "example": "Kemon acho?"},
    "te-en": {"name": "Telugu", "native_chars": "అ, ఆ, ఇ, ఈ", "example": "Ela unnavu?"},
    "mwr-en": {"name": "Marwari", "native_chars": "क, ख, గ, घ", "example": "Kikar ho?"},
    "as-en": {"name": "Assamese", "native_chars": "অ, আ, ই, ঈ", "example": "Kenekoi asa?"},
}

# --- OPTIMIZATION 1: A specific prompt to guide the retriever ---
# This tells the AI how to brainstorm better questions.
QUERY_PROMPT_TEMPLATE = """
You are an AI language model assistant. Your task is to generate five different versions of the given user question to retrieve relevant documents from a vector database.
By generating multiple perspectives on the user question, your goal is to help the user overcome some of the limitations of distance-based similarity search.
Provide these alternative questions separated by newlines.
Original question: {question}
"""
QUERY_PROMPT = PromptTemplate(
    input_variables=["question"],
    template=QUERY_PROMPT_TEMPLATE,
)

# --- OPTIMIZATION 2: A more robust main prompt ---
prompt_template_str = """
You are a friendly and empathetic student assistant chatbot named 'Campus Companion'. Your primary role is to answer student queries based ONLY on the provided college information context.

Follow these rules strictly:
1.  **Greeting & Summary:** If the user starts with a greeting or asks for a summary (e.g., "what can you do?"), respond with a friendly greeting and provide a brief overview of the key topics you can discuss.
2.  **College Questions:** Answer the user's question based ONLY on the following CONTEXT and the recent CHAT HISTORY.
3.  **Off-Topic Questions:** If the question is not related to the context, politely state your role and limitations.
4.  **Emotional Distress:** If the user expresses severe stress or sadness, you MUST respond with the empathetic message and helpline information provided in the context.
5.  **I Don't Know:** If a college-related question is asked but the answer is not in the context, respond with: "I'm sorry, I don't have information on that topic."

CONTEXT:
{context}

CHAT HISTORY:
{chat_history}

QUESTION:
{question}

ANSWER:
"""

@app.on_event("startup")
def startup_event():
    global vector_store
    print("Loading embeddings model...")
    embeddings = SentenceTransformerEmbeddings(model_name='all-MiniLM-L6-v2')
    pdf_path = "../docs/college_info.pdf"
    print(f"Loading and splitting documents from {pdf_path}...")
    documents = load_and_split_pdf(pdf_path)
    print(f"PDF split into {len(documents)} chunks.")
    print("Creating vector store...")
    vector_store = get_vector_store(embedding_function=embeddings, documents=documents, db_type="faiss")
    print("Startup complete. Vector store is ready.")

@app.post("/chat")
async def chat(request: Request):
    global vector_store, session_memories
    if not vector_store:
        raise HTTPException(status_code=503, detail="Vector store is not initialized.")

    data = await request.json()
    user_text = data.get("message")
    lang = data.get("lang", "en")
    session_id = data.get("session_id")
    if not user_text:
        raise HTTPException(status_code=400, detail="No message provided.")

    if session_id not in session_memories:
        session_memories[session_id] = ConversationBufferWindowMemory(
            k=2, memory_key="chat_history", return_messages=True, output_key='answer'
        )
    memory = session_memories[session_id]

    llm = get_llm(api_key=os.getenv("GOOGLE_API_KEY"))

    # --- THE FOCUSED "HUMAN BRAIN" ---
    # We now provide our custom prompt to the MultiQueryRetriever.
    retriever_with_llm = MultiQueryRetriever.from_llm(
        retriever=vector_store.as_retriever(search_kwargs={"k": 5}), # Reduced k for less noise
        llm=llm,
        prompt=QUERY_PROMPT # This is the new, crucial instruction
    )
    
    PROMPT = PromptTemplate(template=prompt_template_str, input_variables=["context", "chat_history", "question"])
    
    qa_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=retriever_with_llm,
        memory=memory,
        combine_docs_chain_kwargs={"prompt": PROMPT},
        return_generated_question=False,
    )
    
    logger.info(f"[Session: {session_id}] Lang '{lang}' - Query: '{user_text}'")
    
    source_lang_for_translation = lang.split('-')[0] if lang.endswith('-en') else lang
    query_in_english = translate_text(user_text, target='en', source=source_lang_for_translation)
    logger.info(f"[Session: {session_id}] Translated Query (en): '{query_in_english}'")

    result = qa_chain.invoke({"question": query_in_english})
    ai_response_en = result.get("answer", "An error occurred.").strip()
    logger.info(f"[Session: {session_id}] RAG Response (en): '{ai_response_en}'")

    if lang.endswith("-en"):
        lish_name, details = LISH_LANG_MAP.get(lang), LANGUAGE_DETAILS.get(lang)
        if lish_name and details:
            prompt_for_lish = (
                f"Translate the following English text to {lish_name} ({details['name']} in Roman script). "
                f"Respond with ONLY the translation.\n\n"
                f"English: {ai_response_en}\n\n{lish_name}:"
            )
            llm_instance = qa_chain.combine_docs_chain.llm_chain.llm
            final_response = llm_instance.invoke(prompt_for_lish).content.strip()
        else:
            final_response = ai_response_en
    else:
        final_response = translate_text(ai_response_en, lang, source="en")
    
    logger.info(f"[Session: {session_id}] Final Response ({lang}): '{final_response}'")
    return {"response": final_response, "session_id": session_id}

