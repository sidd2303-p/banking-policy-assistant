import streamlit as st
from utils.ai_helper import get_ai_response, get_rag_response
from utils.rag_pipeline import process_pdf, get_relevant_context

st.set_page_config(page_title="Banking Assistant", layout="wide")

# ---------------- STYLE ---------------- #
st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
        color: white;
    }
    .main-title {
        text-align: center;
        font-size: 42px;
        font-weight: bold;
    }
    .subtitle {
        text-align: center;
        color: #aaa;
        margin-bottom: 20px;
    }
    .footer {
        text-align: center;
        color: gray;
        margin-top: 40px;
    }
</style>
""", unsafe_allow_html=True)

# ---------------- TITLE ---------------- #
st.markdown('<div class="main-title">🏦 Corporate Banking Policy Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">AI-powered banking assistant with RAG</div>', unsafe_allow_html=True)

# ---------------- SESSION ---------------- #
if "messages" not in st.session_state:
    st.session_state.messages = []

if "vector_db" not in st.session_state:
    st.session_state.vector_db = None

if "last_context" not in st.session_state:
    st.session_state.last_context = ""

# ---------------- SIDEBAR ---------------- #
st.sidebar.title("📄 Upload PDF")

uploaded_file = st.sidebar.file_uploader("Upload PDF", type="pdf")

if uploaded_file:
    st.sidebar.success("File uploaded")

    with open("temp.pdf", "wb") as f:
        f.write(uploaded_file.read())

    if st.sidebar.button("⚙️ Process Document"):
        with st.spinner("Processing..."):
            try:
                st.session_state.vector_db = process_pdf("temp.pdf")
                st.sidebar.success("✅ Ready for Q&A")
            except Exception as e:
                st.sidebar.error(f"Error: {e}")

# Clear chat
if st.sidebar.button("🗑️ Clear Chat"):
    st.session_state.messages = []
    st.session_state.vector_db = None
    st.session_state.last_context = ""
    st.rerun()

# Download chat
if st.session_state.messages:
    chat_text = "\n".join(
        [f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages]
    )
    st.sidebar.download_button("📥 Download Chat", chat_text, "chat.txt")

# ---------------- QUICK BUTTONS ---------------- #
st.markdown("### ⚡ Quick Actions")

col1, col2 = st.columns(2)

quick_question = None

if col1.button("📘 What is KYC?"):
    quick_question = "Explain KYC in simple terms"

if col2.button("💼 Loan Process"):
    quick_question = "Explain business loan process"

# ---------------- CHAT ---------------- #
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

user_input = st.chat_input("💬 Ask something...")

if quick_question:
    user_input = quick_question

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("🤖 Thinking..."):
            try:
                if st.session_state.vector_db:
                    context = get_relevant_context(
                        st.session_state.vector_db, user_input
                    )
                    st.session_state.last_context = context
                    reply = get_rag_response(user_input, context)
                else:
                    reply = get_ai_response(st.session_state.messages)

                st.write(reply)

            except Exception as e:
                st.error(f"Error: {e}")

    st.session_state.messages.append({"role": "assistant", "content": reply})

# ---------------- SOURCE VIEW ---------------- #
if st.session_state.last_context:
    with st.expander("📌 View Answer Source (from PDF)"):
        st.write(st.session_state.last_context)

# ---------------- FOOTER ---------------- #
st.markdown("---")
st.markdown(
    "<div class='footer'>🚀 Built by <b>Muskan</b>, <b>Siddharth</b>, <b>Pratham</b></div>",
    unsafe_allow_html=True
)