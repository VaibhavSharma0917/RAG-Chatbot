import os
import streamlit as st
from rag_chatbot_pipeline import ClassBasedRAGChatbot

st.title("RAG Based Chat App")

# 1. Configure GEMINI_API_KEY in the environment for the ClassBasedRAGChatbot
gemini_key = os.environ.get("GEMINI_API_KEY")

if not gemini_key:
    try:
        # Check Streamlit secrets if available
        if "GEMINI_API_KEY" in st.secrets:
            gemini_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass

if gemini_key:
    os.environ["GEMINI_API_KEY"] = gemini_key
else:
    st.error("🔑 GEMINI_API_KEY is not set. Please set the GEMINI_API_KEY environment variable or configure Streamlit secrets.")
    st.stop()

# 2. Hardcode PDF Path (relative to the app)
HARDCODED_PDF = "./lic.pdf"

# 3. Cache the Chatbot instance to load models only once
@st.cache_resource
def get_chatbot():
    # Instantiate the chatbot class matching the parameters in rag_chatbot_pipeline.py
    bot = ClassBasedRAGChatbot(
        db_dir="./rag_db",
        llm_model="gemini-2.5-flash"
    )
    # Ingest the hardcoded PDF
    if os.path.exists(HARDCODED_PDF):
        bot.ingest_pdf(HARDCODED_PDF)
    return bot

# Initialize RAG chatbot
chatbot = get_chatbot()

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "sources" in message and message["sources"]:
            with st.expander("View Source References"):
                for idx, src in enumerate(message["sources"], 1):
                    doc = src["document"]
                    st.write(f"**Reference {idx} — Page {doc.metadata.get('page')} (Score: {src['score']:.4f})**")
                    st.write(doc.page_content)

# Accept user input
if prompt := st.chat_input("Ask a question about the document..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)

    # Display assistant response
    with st.chat_message("assistant"):
        with st.spinner("Retrieving and generating..."):
            # Use the .ask() method defined in ClassBasedRAGChatbot
            result = chatbot.ask(prompt, initial_k=10, final_k=3)
            answer = result["answer"]
            sources = result["sources"]

            # Display generated answer
            st.markdown(answer)
            
            # Display source expander if sources were retrieved
            if sources:
                with st.expander("View Source References"):
                    for idx, src in enumerate(sources, 1):
                        doc = src["document"]
                        st.write(f"**Reference {idx} — Page {doc.metadata.get('page')} (Score: {src['score']:.4f})**")
                        st.write(doc.page_content)

        # Add assistant message to chat history
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "sources": sources
        })