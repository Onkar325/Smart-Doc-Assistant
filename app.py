"""Streamlit UI:  streamlit run app.py"""
import os

import streamlit as st
from dotenv import load_dotenv

from rag import RAGIndex

load_dotenv()

st.set_page_config(
    page_title="Smart Document Assistant",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,520;9..144,680&family=Outfit:wght@360;480;600&display=swap');

html, body, [class*="css"] {
  font-family: "Outfit", sans-serif;
}
.stApp {
  background:
    radial-gradient(900px 480px at 8% -10%, rgba(240,180,41,0.16), transparent 55%),
    radial-gradient(700px 420px at 100% 0%, rgba(61,190,182,0.12), transparent 50%),
    #0c0f14;
}
#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; }
.block-container { padding-top: 1.4rem; padding-bottom: 4rem; max-width: 1180px; }

.hero {
  position: relative;
  overflow: hidden;
  border: 1px solid rgba(246,241,231,0.08);
  background: linear-gradient(160deg, rgba(22,27,36,0.92), rgba(12,15,20,0.72));
  border-radius: 28px;
  padding: 2.1rem 2.2rem 1.7rem;
  margin-bottom: 1.15rem;
  animation: rise 0.7s ease both;
}
.hero h1 {
  font-family: "Fraunces", serif;
  font-weight: 680;
  font-size: clamp(2.1rem, 4vw, 3.4rem);
  line-height: 1.02;
  letter-spacing: -0.03em;
  margin: 0.35rem 0 0.55rem;
  color: #f6f1e7;
}
.hero h1 em {
  font-style: italic;
  color: #f0b429;
}
.lede { color: #c9c2b4; font-size: 1.05rem; max-width: 38rem; margin: 0; }
.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  font-size: 0.78rem;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: #f0b429;
  font-weight: 600;
}
.dot {
  width: 8px; height: 8px; border-radius: 99px;
  background: #3dbeb6;
  box-shadow: 0 0 0 0 rgba(61,190,182,0.7);
  animation: pulse 1.8s ease infinite;
}
.sheets { position: absolute; right: 36px; top: 28px; width: 180px; height: 150px; pointer-events: none; }
.sheet {
  position: absolute; width: 92px; height: 118px; border-radius: 10px;
  background: linear-gradient(180deg, #f6f1e7, #e7dcc6);
  box-shadow: 0 18px 40px rgba(0,0,0,0.35);
}
.sheet span {
  display: block; height: 6px; margin: 14px 12px 0; border-radius: 99px; background: rgba(12,15,20,0.16);
}
.sheet span:nth-child(2) { width: 70%; }
.sheet span:nth-child(3) { width: 84%; }
.sheet span:nth-child(4) { width: 52%; }
.s1 { transform: rotate(-10deg); animation: drift 5.5s ease-in-out infinite; }
.s2 { left: 42px; top: 12px; transform: rotate(6deg); background: linear-gradient(180deg, #fff, #f0b429); animation: drift 6.2s ease-in-out infinite reverse; }
.s3 { left: 78px; top: 4px; transform: rotate(14deg); animation: drift 4.8s ease-in-out 0.4s infinite; }
.scanline {
  position: absolute; left: 8px; right: 8px; height: 18px;
  background: linear-gradient(180deg, transparent, rgba(61,190,182,0.55), transparent);
  animation: scan 2.8s linear infinite;
}

.pills { display: flex; flex-wrap: wrap; gap: 0.55rem; margin-top: 1.15rem; }
.pill {
  border: 1px solid rgba(246,241,231,0.1);
  background: rgba(255,255,255,0.03);
  color: #f6f1e7;
  border-radius: 999px;
  padding: 0.38rem 0.75rem;
  font-size: 0.84rem;
  animation: rise 0.8s ease both;
}
.pill b { color: #f0b429; font-weight: 600; }

.stage {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0.7rem;
  margin: 0.2rem 0 1.1rem;
}
.step {
  position: relative;
  border-radius: 18px;
  padding: 0.95rem 0.95rem 0.85rem;
  background: rgba(20,25,34,0.85);
  border: 1px solid rgba(246,241,231,0.07);
  min-height: 118px;
  animation: rise 0.75s ease both;
  transition: transform 0.25s ease, border-color 0.25s ease;
}
.step:hover { transform: translateY(-4px); border-color: rgba(240,180,41,0.45); }
.step .n {
  font-family: "Fraunces", serif;
  color: #f0b429;
  font-size: 1.35rem;
}
.step h3 { margin: 0.15rem 0 0.25rem; font-size: 0.98rem; color: #f6f1e7; }
.step p { margin: 0; color: #b7b0a3; font-size: 0.84rem; line-height: 1.35; }
.step:nth-child(1) { animation-delay: 0.05s; }
.step:nth-child(2) { animation-delay: 0.12s; }
.step:nth-child(3) { animation-delay: 0.19s; }
.step:nth-child(4) { animation-delay: 0.26s; }

.panel {
  border-radius: 22px;
  border: 1px solid rgba(246,241,231,0.08);
  background: rgba(20,25,34,0.72);
  padding: 1.05rem 1.1rem 0.4rem;
  margin-bottom: 0.8rem;
  animation: rise 0.7s ease 0.1s both;
}
.panel h2 {
  font-family: "Fraunces", serif;
  font-size: 1.45rem;
  margin: 0 0 0.2rem;
}
.panel .hint { color: #b7b0a3; margin: 0 0 0.6rem; font-size: 0.92rem; }

.story {
  min-height: 340px;
  border-radius: 28px;
  padding: 2rem 2.1rem;
  border: 1px solid rgba(246,241,231,0.08);
  background:
    radial-gradient(500px 220px at 90% 20%, rgba(240,180,41,0.18), transparent 60%),
    linear-gradient(165deg, #171d28, #10141b);
  animation: rise 0.55s ease both;
  overflow: hidden;
  position: relative;
}
.story .kicker { letter-spacing: 0.18em; text-transform: uppercase; color: #3dbeb6; font-size: 0.75rem; font-weight: 600; }
.story h2 {
  font-family: "Fraunces", serif;
  font-size: clamp(2rem, 4vw, 3.1rem);
  line-height: 1.05;
  margin: 0.4rem 0 0.7rem;
  max-width: 16ch;
}
.story p.big { font-size: 1.12rem; color: #d8d1c4; max-width: 38rem; }
.orb {
  position: absolute; right: -40px; bottom: -50px;
  width: 240px; height: 240px; border-radius: 50%;
  background: radial-gradient(circle at 35% 35%, #f0b429, #3dbeb6 55%, transparent 70%);
  filter: blur(2px);
  animation: spin 14s linear infinite;
  opacity: 0.85;
}

div[data-testid="stChatMessage"] {
  border-radius: 18px;
  border: 1px solid rgba(246,241,231,0.06);
  background: rgba(255,255,255,0.025);
  padding: 0.35rem 0.5rem;
  margin-bottom: 0.45rem;
  animation: rise 0.35s ease both;
}
div[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #12171f, #0c0f14);
  border-right: 1px solid rgba(246,241,231,0.06);
}
.side-brand {
  font-family: "Fraunces", serif;
  font-size: 1.35rem;
  margin: 0.2rem 0 0.15rem;
}
.side-brand span { color: #f0b429; }
.side-sub { color: #b7b0a3; font-size: 0.86rem; margin-bottom: 0.8rem; }

.stButton > button[kind="primary"] {
  border-radius: 999px !important;
  font-weight: 600 !important;
  border: none !important;
  color: #1a1203 !important;
  background: linear-gradient(90deg, #f0b429, #ffd27a) !important;
  box-shadow: 0 8px 24px rgba(240,180,41,0.25);
  transition: transform 0.18s ease;
}
.stButton > button[kind="primary"]:hover { transform: translateY(-1px) scale(1.01); }
.stButton > button { border-radius: 999px !important; }

@keyframes rise {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: none; }
}
@keyframes drift {
  0%, 100% { translate: 0 0; }
  50% { translate: 0 -10px; }
}
@keyframes pulse {
  0% { box-shadow: 0 0 0 0 rgba(61,190,182,0.55); }
  70% { box-shadow: 0 0 0 10px rgba(61,190,182,0); }
  100% { box-shadow: 0 0 0 0 rgba(61,190,182,0); }
}
@keyframes scan {
  0% { top: 8px; opacity: 0; }
  15% { opacity: 1; }
  100% { top: 96px; opacity: 0; }
}
@keyframes spin { to { transform: rotate(360deg); } }

@media (max-width: 900px) {
  .stage { grid-template-columns: 1fr 1fr; }
  .sheets { display: none; }
}
</style>
""",
    unsafe_allow_html=True,
)

STORY = [
    {
        "kicker": "01  ·  The promise",
        "title": "Ask the document. Get the page.",
        "body": "Drop in a PDF, Word file, or notes. Questions come back with the passage they came from, so a demo stays honest.",
    },
    {
        "kicker": "02  ·  Read",
        "title": "Every page stays a page.",
        "body": "Files are parsed page by page. A citation can point at p.4 because the chunk never crossed a page boundary.",
    },
    {
        "kicker": "03  ·  Remember",
        "title": "Overlapping windows, local vectors.",
        "body": "Text is cut into overlapping chunks and embedded on your machine with BAAI/bge-small. FAISS finds the closest passages.",
    },
    {
        "kicker": "04  ·  Answer",
        "title": "Groq writes. The sources stay attached.",
        "body": "GPT-OSS 120B answers only from those passages and tags each claim. If it is not in the file, it says so.",
    },
]


def render_hero():
    st.markdown(
        """
<div class="hero">
  <div class="sheets" aria-hidden="true">
    <div class="sheet s1"><span></span><span></span><span></span><span></span></div>
    <div class="sheet s2"><span></span><span></span><span></span><span></span>
      <div class="scanline"></div>
    </div>
    <div class="sheet s3"><span></span><span></span><span></span><span></span></div>
  </div>
  <div class="eyebrow"><span class="dot"></span> Document intelligence</div>
  <h1>Read less.<br><em>Ask better.</em></h1>
  <p class="lede">A local retrieval assistant for PDFs, Word files, and notes. Answers stay tied to the page they came from.</p>
  <div class="pills">
    <div class="pill"><b>01</b> Parse by page</div>
    <div class="pill"><b>02</b> Embed on device</div>
    <div class="pill"><b>03</b> Cite every claim</div>
  </div>
</div>
<div class="stage">
  <div class="step"><div class="n">01</div><h3>Upload</h3><p>PDF, DOCX, or TXT. Several files at once.</p></div>
  <div class="step"><div class="n">02</div><h3>Index</h3><p>Chunks, overlap, and a cosine FAISS index.</p></div>
  <div class="step"><div class="n">03</div><h3>Ask</h3><p>Top passages go to Groq with a strict prompt.</p></div>
  <div class="step"><div class="n">04</div><h3>Cite</h3><p>Open the source snippet under each answer.</p></div>
</div>
""",
        unsafe_allow_html=True,
    )


def render_story():
    slide = st.session_state.slide
    item = STORY[slide]
    st.markdown(
        f"""
<div class="story">
  <div class="orb"></div>
  <div class="kicker">{item["kicker"]}</div>
  <h2>{item["title"]}</h2>
  <p class="big">{item["body"]}</p>
</div>
""",
        unsafe_allow_html=True,
    )
    def step(delta: int):
        st.session_state.slide = max(0, min(len(STORY) - 1, st.session_state.slide + delta))

    def open_workspace():
        st.session_state.view = "Workspace"
        st.session_state.slide = 0

    cols = st.columns([1, 1, 3])
    with cols[0]:
        st.button("Back", disabled=slide == 0, use_container_width=True, on_click=step, args=(-1,))
    with cols[1]:
        if slide == len(STORY) - 1:
            st.button("Start workspace", type="primary", use_container_width=True, on_click=open_workspace)
        else:
            st.button("Next", type="primary", use_container_width=True, on_click=step, args=(1,))
    with cols[2]:
        st.caption(f"Slide {slide + 1} of {len(STORY)}")


with st.sidebar:
    st.markdown(
        '<div class="side-brand">Lumen <span>Docs</span></div>'
        '<div class="side-sub">Cited answers from your own files.</div>',
        unsafe_allow_html=True,
    )
    view = st.radio(
        "View",
        ["Workspace", "Story"],
        horizontal=True,
        key="view",
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("**Model**")
    api_key = st.text_input("Groq API key", type="password", value=os.getenv("GROQ_API_KEY", ""))
    model = st.text_input("Groq model", value=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"))
    st.markdown("**Retrieval**")
    chunk_size = st.slider("Chunk size (characters)", 300, 2000, 800, 100)
    overlap = st.slider("Chunk overlap", 0, 400, 150, 25)
    top_k = st.slider("Passages retrieved (top-k)", 1, 10, 4)
    if "rag" in st.session_state:
        st.success("Index is ready. Ask below.")
    else:
        st.info("No index yet. Process a file to begin.")

if "slide" not in st.session_state:
    st.session_state.slide = 0
if "messages" not in st.session_state:
    st.session_state.messages = []

render_hero()

if view == "Story":
    render_story()
    st.stop()

left, right = st.columns([1.15, 0.85], gap="large")

with left:
    st.markdown(
        '<div class="panel"><h2>Library</h2>'
        '<p class="hint">Add the files you want this session to know.</p></div>',
        unsafe_allow_html=True,
    )
    files = st.file_uploader(
        "Upload PDF / DOCX / TXT",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )
    ready = bool(files and api_key)
    if st.button("Process documents", type="primary", disabled=not ready, use_container_width=True):
        with st.spinner("Parsing pages, cutting chunks, embedding locally…"):
            try:
                rag = RAGIndex(api_key, model)
                n = rag.build({f.name: f.getvalue() for f in files}, chunk_size, overlap)
                st.session_state.rag = rag
                st.session_state.messages = []
                st.success(f"Indexed {n} chunks from {len(files)} file(s).")
            except Exception as e:
                st.error(f"Could not process documents: {e}")
    if files:
        st.caption(f"{len(files)} file(s) selected · chunk {chunk_size} · overlap {overlap} · top-{top_k}")

with right:
    indexed = "rag" in st.session_state
    title = "Conversation" if indexed else "Waiting for a library"
    hint = (
        "Answers open with the passage they used."
        if indexed
        else "Process a document and the chat will unlock here."
    )
    st.markdown(
        f'<div class="panel"><h2>{title}</h2><p class="hint">{hint}</p></div>',
        unsafe_allow_html=True,
    )
    if not indexed and not st.session_state.messages:
        st.markdown(
            """
<div class="story" style="min-height:180px;padding:1.4rem 1.5rem;">
  <div class="kicker">Empty library</div>
  <h2 style="font-size:1.8rem;">Nothing to search yet.</h2>
  <p class="big">Upload a file on the left. The first question is more interesting once the pages are in the index.</p>
</div>
""",
            unsafe_allow_html=True,
        )

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        for chunk, score in m.get("sources", []):
            loc = f"p.{chunk.page}" if chunk.page else "n/a"
            with st.expander(f"{chunk.source} ({loc}) · similarity {score:.2f}"):
                st.write(chunk.text)

if "rag" in st.session_state:
    if q := st.chat_input("Ask a question about your documents"):
        st.session_state.messages.append({"role": "user", "content": q})
        with st.spinner("Searching the index and drafting a cited answer…"):
            try:
                ans, hits = st.session_state.rag.answer(q, top_k)
            except Exception as e:
                ans, hits = f"Error: {e}", []
        st.session_state.messages.append({"role": "assistant", "content": ans, "sources": hits})
        st.rerun()
