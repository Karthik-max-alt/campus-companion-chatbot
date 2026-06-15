import streamlit as st
import requests
import uuid

# --- 1. Page Configuration ---
st.set_page_config(
    page_title="Campus Companion",
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="auto"
)

# --- 2. Advanced Custom CSS for a Professional & Attractive Look ---
st.markdown("""
<style>
    /* Import a friendly, modern font from Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap');

    /* Main app styling */
    .stApp {
        background-color: #F0F2F6;
        font-family: 'Poppins', sans-serif;
    }

    /* --- NEW: Animation for messages --- */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }

    /* Custom Header Styling */
    .header {
        background: linear-gradient(135deg, #6A11CB 0%, #2575FC 100%);
        border-radius: 15px;
        padding: 2.5rem;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 16px rgba(0,0,0,0.1);
        animation: fadeIn 0.5s ease-out;
    }
    .header h1 {
        font-weight: 700;
        font-size: 2.8rem;
    }
    .header p {
        font-size: 1.15rem;
        opacity: 0.9;
    }

    /* Chat bubble styling */
    .stChatMessage {
        border-radius: 18px;
        padding: 1.3rem;
        box-shadow: 0 4px 8px rgba(0,0,0,0.07);
        border: 1px solid #E0E0E0;
        animation: fadeIn 0.4s ease-in-out;
    }

    /* User's message bubble */
    [data-testid="stChatMessage"][aria-label*="user"] {
        background-color: #FFFFFF;
        border-left: 6px solid #2575FC;
    }

    /* Bot's message bubble */
    [data-testid="stChatMessage"][aria-label*="assistant"] {
        background-color: #F8F9FA;
        border-left: 6px solid #6A11CB;
    }
    
    /* --- NEW: Styling for the chat container --- */
    [data-testid="stVerticalBlock"] {
        background-color: #FFFFFF;
        border-radius: 15px;
        padding: 1rem;
        box-shadow: inset 0 2px 4px rgba(0,0,0,0.04);
    }

    /* "New Chat" button styling */
    .stButton>button {
        border-radius: 25px;
        border: 2px solid #6A11CB;
        background-color: #6A11CB;
        color: white;
        font-weight: 600;
        transition: all 0.3s ease;
        padding: 0.5rem 1.5rem;
    }
    .stButton>button:hover {
        background-color: #5e0eae;
        border-color: #5e0eae;
        transform: scale(1.05);
    }
    
    /* --- NEW: Styling for the chat input bar --- */
    [data-testid="stChatInput"] {
        background-color: #FFFFFF;
        border-radius: 25px;
        padding: 0.5rem 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }

</style>
""", unsafe_allow_html=True)

# --- 3. App Header ---
st.markdown("""
<div class="header">
    <h1>🎓 Campus Companion</h1>
    <p>Your friendly AI assistant for all college-related queries!</p>
</div>
""", unsafe_allow_html=True)


# --- 4. Language Selection and New Chat Button ---
language_options = {
    "English": "en", "हिंदी (Hindi)": "hi", "Hinglish": "hi-en",
    "తెలుగు (Telugu)": "te", "Teluglish": "te-en", "ଓଡ଼ିଆ (Odia)": "or",
    "Odilish": "or-en", "বাংলা (Bengali)": "bn", "Banglish": "bn-en",
    "मारवाड़ी (Marwari)": "mwr", "Marwarlish": "mwr-en",
    "অসমীয়া (Assamese)": "as", "Assamlish": "as-en"
}

col1, col2 = st.columns([3, 1])
with col1:
    selected_language_label = st.selectbox("Choose language", language_options.keys(), label_visibility="collapsed")
    lang = language_options[selected_language_label]
with col2:
    if st.button("🆕 New Chat"):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.history = []
        st.rerun()

# --- 5. Session State and Welcome Message ---
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "history" not in st.session_state:
    st.session_state.history = []
    # --- NEW: Add a welcome message on the first run ---
    st.session_state.history.append(("assistant", "Welcome! I'm your Campus Companion. You can ask me about admissions, library hours, or even for study tips."))


# --- 6. Display Chat History ---
chat_container = st.container(height=400, border=False)
with chat_container:
    for role, msg in st.session_state.history:
        avatar_icon = "🧑‍🎓" if role == "user" else "🤖"
        st.chat_message(role, avatar=avatar_icon).write(msg)

# --- 7. Chat Input and Backend Communication ---
prompt = st.chat_input("Ask me anything about the college...")

if prompt:
    st.session_state.history.append(("user", prompt))
    st.chat_message("user", avatar="🧑‍🎓").write(prompt)

    with st.spinner("Thinking..."):
        try:
            response = requests.post(
                "http://localhost:8000/chat",
                json={
                    "message": prompt,
                    "lang": lang,
                    "session_id": st.session_state.session_id
                }
            ).json()

            bot_response = response.get("response", "Sorry, something went wrong on my end.")
            st.session_state.history.append(("assistant", bot_response))
            st.rerun()

        except requests.exceptions.RequestException as e:
            error_message = f"Oh no! I couldn't connect to my brain. Please check if the backend server is running."
            st.session_state.history.append(("assistant", error_message))
            st.rerun()

