from langchain_ollama import ChatOllama

def get_offline_llm():
    return ChatOllama(
        model="llama3",
        temperature=0.2,
        num_ctx=2048
    )

def get_llm(api_key=None):
    return get_offline_llm()