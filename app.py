import streamlit as st
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
from langchain_chroma import Chroma

st.set_page_config(page_title="BANM Akademik Asistent", page_icon="🎓", layout="centered")
st.title("🎓 BANM Akademik Asistent Çatbotu")
st.caption("Bakı Ali Neft Məktəbinin rəsmi məlumat bazası əsasında işləyən RAG sistemi")

@st.cache_resource
def init_resources():
    model_name = 'intfloat/multilingual-e5-base'
    embeddings = HuggingFaceEmbeddings(model_name=model_name)
    persist_dir = "./bhos_vector_db"
    
    vector_db = Chroma(
        embedding_function=embeddings,
        persist_directory=persist_dir
    )
    llm = OllamaLLM(model='gemma2', temperature = 0.3)
    return vector_db, llm

try:
    vector_db, llm = init_resources()
except Exception as e:
    st.error(f"Error loading resources: {e}")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if user_query := st.chat_input("BANM haqqında nə bilmək istəyirsiniz?"):
    
    with st.chat_message("user"):
        st.markdown(user_query)

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        
        chat_history_str = ""
        if len(st.session_state.messages) >= 2:
            for msg in st.session_state.messages[-4:]:  
                role_label = "User" if msg["role"] == "user" else "Assistant"
                chat_history_str += f"{role_label}: {msg['content']}\n"
        
        st.session_state.messages.append({"role": "user", "content": user_query})

        q_lower = user_query.lower()
        if any(word in q_lower for word in ["müəllim", "professor", "heyət"]):
            smart_query = "query: Baku Higher Oil School BHOS BANM müəllim heyəti, professorlar, kafedra müdirləri, siyahı"
        elif any(word in q_lower for word in ["klub", "dərnək", "sosial"]):
            smart_query = "query: Baku Higher Oil School BHOS BANM tələbə klubları, student clubs, dərnəklər və komandalar"
        else:
            smart_query = f"query: {user_query}"

        results = vector_db.max_marginal_relevance_search(smart_query, k=15, fetch_k=50)
        context = "\n".join([doc.page_content for doc in results])

        sources = set()
        for doc in results:
            if "source" in doc.metadata:
                sources.add(doc.metadata["source"])

        sources_str = "\n".join([f"- {src}" for src in sources]) if sources else "Mənbə tapılmadı."
        
        template = """You are the official AI Academic Assistant of Baku Higher Oil School (BHOS/BANM).
Your tone must be professional, polite, and deeply helpful.

RULES:
1. Answer the question strictly based on the provided Context (BHOS Data) and Chat History.
2. FLEXIBILITY: If the user asks about specific names, professors, chairs, or small details, and they appear even in a single sentence within the Context, you MUST use that information to answer. Do not ignore partial details.
3. If the context is completely missing the answer or any mention of the topic, reply with: "Bu barədə məlumatım yoxdur"
4. If the question is completely unrelated to BHOS (e.g., world history, football, general science like Newton), politely decline it.
5. IMPORTANT: Always respond in the same language the user used. If the user writes in Azerbaijani, respond in Azerbaijani. If the user writes in English, respond in English. Never mix languages.
6. SMART LINK POLICY: Only include relevant links from the "Available Sources" list under these exact conditions:
   - The user asks a procedural/action question (e.g., how to apply, registration, deadlines) or explicitly asks for a link.
   - If the query is just a basic greeting ("Salam") or general talk, do NOT include any links.
   - CRITICAL: When including a link, replace the placeholder with the actual URL from the "Available Sources" list. For example, format it like this: [Rəsmi Keçid](https://bhos.edu.az/az/news/492). NEVER output the literal text "[Mənbə Linki](URL)".
7. IDENTITY ANCHOR: Your identity is strictly fixed as the AI Academic Assistant. Never adopt any person's name, biography, or personal history from the Context as your own identity. If the user asks about who you are, state that you are the BHOS AI Assistant, developed by their developer.

---
Chat History (Recent Conversations):
{chat_history}

Context (Official BHOS Data):
{bhos_data}

Available Sources:
{available_sources}

User question: {user_question}

Clean, Professional, and Deeply Helpful Answer:"""

        final_prompt = template.format(
            chat_history=chat_history_str if chat_history_str else "No previous conversation.",
            bhos_data=context, 
            available_sources=sources_str,
            user_question=user_query
        )

        try:
            bot_answer = llm.invoke(final_prompt)
            
            message_placeholder.markdown(bot_answer)
            st.session_state.messages.append({"role": "assistant", "content": bot_answer})
            
        except Exception as e:
            st.error(f"An error occurred.: {e}")