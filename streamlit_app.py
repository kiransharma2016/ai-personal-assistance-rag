"""Web UI for the PDF RAG assistant (Streamlit). Run: py -m streamlit run streamlit_app.py"""
import hashlib
import json
import re
import sys
import time
import types
from datetime import datetime
from pathlib import Path

import streamlit as st

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
try:
    import tkinter  # noqa: F401  The desktop module imports tkinter; servers such as Codespaces may lack it.
except ImportError:
    stub = types.ModuleType("tkinter")
    stub.filedialog = stub.ttk = types.ModuleType("tkinter.sub")
    sys.modules.update({"tkinter": stub, "tkinter.filedialog": stub.filedialog, "tkinter.ttk": stub.ttk})
import chat_rag_gui as rag  # noqa: E402  Reuse the tested retrieval and answering code unchanged.

import os  # noqa: E402
# On a CPU-only server (e.g. Codespaces) send fewer excerpts so answers come back faster.
if os.getenv("RAG_TOP_K"):
    rag.TOP_K = int(os.environ["RAG_TOP_K"])
CPU_NOTE = " This server has no GPU: an answer takes about 1–2 minutes." if os.getenv("CODESPACES") else ""

st.set_page_config(page_title="AI Personal Assistant · PDF RAG", page_icon="📄", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 3.2rem; max-width: 1150px;}
.hero {background: linear-gradient(120deg, #1e3a8a 0%, #2563eb 55%, #0ea5e9 100%); color: #fff;
       padding: 1.3rem 1.6rem; border-radius: 14px; margin-bottom: 1rem;}
.hero h1 {color: #fff; font-size: 1.65rem; margin: 0 0 .25rem 0; padding: 0;}
.hero p {margin: 0; opacity: .92; font-size: .98rem;}
.chip {display: inline-block; background: #e0ecff; color: #1e3a8a; border-radius: 999px;
       padding: 2px 10px; margin: 2px 4px 2px 0; font-size: .82rem; font-weight: 600;}
.meta {color: #6b7280; font-size: .8rem; margin-top: .35rem;}
.noans {background: #fff7ed; border-left: 4px solid #f97316; padding: .6rem .8rem; border-radius: 6px;}
.excerpt {background: #f8fafc; border: 1px solid #e5e7eb; border-radius: 8px; padding: .5rem .7rem;
          margin-bottom: .5rem; font-size: .85rem;}
div[data-testid="stSidebar"] .stButton button {width: 100%;}
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def index_store():
    # Shared across reruns: path -> PdfIndex. Background embedding keeps running inside each index.
    return {}


@st.cache_data
def sample_questions():
    try:
        return json.loads((HERE / "rag-test" / "questions.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


@st.cache_data(ttl=30)
def ollama_models():
    # Chat models installed in Ollama (embedding models left out).
    from urllib.request import urlopen
    try:
        with urlopen(f"{rag.OLLAMA}/api/tags", timeout=3) as response:
            names = [m["name"].removesuffix(":latest") for m in json.load(response)["models"]]
    except Exception:  # noqa: BLE001
        return []
    return sorted(n for n in names if "embed" not in n)


def save_upload(upload):
    # Store uploads under a content hash so the same file reuses the page-text and embedding cache.
    data = upload.getvalue()
    folder = rag.CACHE_DIR / "uploads"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{hashlib.sha256(data).hexdigest()[:16]}_{Path(upload.name).name}"
    if not path.exists():
        path.write_bytes(data)
    return path


def load_index(path):
    store = index_store()
    key = str(path)
    if key not in store:
        with st.status(f"Reading **{Path(path).name}**…", expanded=True) as status:
            line = st.empty()
            started = time.time()
            store[key] = rag.PdfIndex(path, progress=lambda message: line.write(message))
            status.update(label=f"Indexed {Path(path).name} in {time.time() - started:.1f} s",
                          state="complete", expanded=False)
    return store[key]


def split_answer(text):
    # chat_rag_gui returns "answer\n\nEvidence:\n...\n\nCited PDF pages: 3, 5".
    body, _, pages = text.rpartition("Cited PDF pages:")
    if not _:
        return text.strip(), "", []
    answer, _, evidence = body.partition("\n\nEvidence:\n")
    # Drop lines that hold only a citation; the page chips already show them.
    answer = "\n".join(line for line in answer.splitlines()
                        if not re.fullmatch(r"\s*\[?PDF p\.?\s*[\d, ]+\]?\s*", line))
    return answer.strip(), evidence.strip(), [p.strip() for p in pages.split(",") if p.strip()]


def render_reply(msg):
    if msg.get("no_answer"):
        st.markdown(f"<div class='noans'>{rag.NO_ANSWER}</div>", unsafe_allow_html=True)
    elif msg.get("error"):
        st.error(msg["content"])
    else:
        st.markdown(msg["content"])
    if msg.get("pages"):
        st.markdown("".join(f"<span class='chip'>📄 PDF p. {p}</span>" for p in msg["pages"]),
                    unsafe_allow_html=True)
    if msg.get("evidence"):
        with st.expander("Evidence quoted from the PDF"):
            st.markdown(msg["evidence"])
    if msg.get("excerpts"):
        with st.expander(f"Retrieved excerpts ({len(msg['excerpts'])})"):
            for page, text in msg["excerpts"]:
                st.markdown(f"<div class='excerpt'><b>PDF p. {page}</b><br>{text[:700]}"
                            f"{'…' if len(text) > 700 else ''}</div>", unsafe_allow_html=True)
    if msg.get("meta"):
        st.markdown(f"<div class='meta'>{msg['meta']}</div>", unsafe_allow_html=True)


# ---------- Sidebar ----------
with st.sidebar:
    st.header("📂 Document")
    source = st.radio("Source", ["Upload a PDF", "Sample PDFs"], horizontal=True, label_visibility="collapsed")
    pdf_path = None
    if source == "Upload a PDF":
        upload = st.file_uploader("Upload a PDF", type=["pdf"])
        if upload:
            pdf_path = save_upload(upload)
    else:
        samples = sorted({q["doc"] for q in sample_questions()})
        found = [p for name in samples for p in (HERE / name, HERE / "rag-test" / name) if p.exists()]
        if found:
            choice = st.selectbox("Sample PDF", found, format_func=lambda p: p.name)
            pdf_path = choice
        else:
            st.info("Put the test PDFs next to this app (see rag-test/README.md).")

    st.header("⚙️ Model")
    models = ollama_models()
    if models:
        default = models.index(rag.MODEL) if rag.MODEL in models else 0
        rag.MODEL = st.selectbox("Answer model", models, index=default)
        st.caption(f"🟢 Ollama connected · embeddings: {rag.EMBED_MODEL or 'off'}")
    else:
        st.caption("🔴 Ollama not reachable at localhost:11434. Start it with `ollama serve`.")

    st.header("🧹 Chat")
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

# ---------- Header ----------
st.markdown("""<div class="hero"><h1>📄 AI Personal Assistant — Ask your PDF</h1>
<p>Private, local retrieval-augmented answers. Every answer quotes its evidence and cites the PDF page.
Runs on Ollama on your own machine — no data leaves it.</p></div>""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

# Start a fresh chat when the user switches to another PDF.
if pdf_path and st.session_state.get("pdf") != str(pdf_path):
    st.session_state.pdf = str(pdf_path)
    st.session_state.messages = []

index = None
if pdf_path:
    try:
        index = load_index(pdf_path)
    except Exception as error:  # noqa: BLE001
        st.error(f"Could not open the PDF: {error}")

if index:
    pages = len({page for page, _ in index.chunks})
    name = Path(pdf_path).name.split("_", 1)[-1] if source == "Upload a PDF" else Path(pdf_path).name
    st.markdown(f"#### 📘 {name}")
    c2, c3, c4 = st.columns(3)
    c2.metric("Pages with text", f"{pages:,}")
    c3.metric("Chunks", f"{len(index.chunks):,}")
    c4.metric("Model", rag.MODEL)
    mode = index.search_mode()
    if index.ready.is_set():
        st.caption(f"🔎 Search mode: **{mode}**")
    else:
        col, btn = st.columns([5, 1])
        col.progress(index.embedded / max(len(index.chunks), 1), text=f"🔎 {mode}")
        btn.button("Refresh")

    # Sample questions for this document.
    doc_qs = [q for q in sample_questions() if q["doc"] == Path(pdf_path).name]
    if doc_qs and not st.session_state.messages:
        st.markdown("**Try a test question:**")
        cols = st.columns(2)
        for n, q in enumerate(doc_qs[:4]):
            if cols[n % 2].button(f"💬 {q['question']}", key=f"q{q['id']}", use_container_width=True):
                st.session_state.pending = q["question"]
else:
    if CPU_NOTE:
        st.warning("⏳" + CPU_NOTE + " Please ask one question at a time and wait for the answer.")
    st.info("👈 Upload a PDF or pick a sample PDF in the sidebar, then ask a question about it.")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="🧑" if msg["role"] == "user" else "🤖"):
        render_reply(msg) if msg["role"] == "assistant" else st.markdown(msg["content"])

question = st.chat_input("Ask a question about the PDF…", disabled=index is None)
question = question or st.session_state.pop("pending", None)

if question and index:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(question)
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner(f"Searching the PDF ({index.search_mode()}) and asking {rag.MODEL}…{CPU_NOTE}"):
            started = time.time()
            reply = {"role": "assistant"}
            try:
                text = index.answer(question)
                answer, evidence, cited = split_answer(text)
                reply.update(content=answer, evidence=evidence, pages=cited,
                             no_answer=rag.is_no_answer(text) or not cited)
                try:
                    reply["excerpts"] = index.retrieve(question)
                except Exception:  # noqa: BLE001
                    pass
            except Exception as error:  # noqa: BLE001
                reply.update(content=str(error), error=True)
            reply["meta"] = f"⏱ {time.time() - started:.1f} s · {rag.MODEL} · {index.search_mode()}"
        render_reply(reply)
    st.session_state.messages.append(reply)

if st.session_state.messages:
    lines = []
    for m in st.session_state.messages:
        if m["role"] == "user":
            lines.append(f"Q: {m['content']}")
        else:
            lines.append(f"A: {m['content']}")
            if m.get("pages"):
                lines.append(f"Cited PDF pages: {', '.join(m['pages'])}")
            lines.append("")
    st.sidebar.download_button("Download chat", "\n".join(lines),
                               file_name=f"chat-{datetime.now():%Y%m%d-%H%M}.txt")
