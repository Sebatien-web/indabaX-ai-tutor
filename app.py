import os
import re
import html
import streamlit as st
from pypdf import PdfReader

# Gemini is optional: the application remains useful without an API key.
try:
    from google import genai
except Exception:
    genai = None

st.set_page_config(
    page_title="IndabaX AI Tutor",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

TEXT = {
    "English": {
        "tag": "A document-grounded learning assistant for secondary students",
        "upload": "Upload learning documents (PDF)",
        "question": "Ask your question",
        "role": "Demo role",
        "subject": "Subject",
        "level": "Level / class",
        "language": "Response language",
        "no_docs": "Upload at least one text-based PDF to ask questions about your learning materials.",
        "no_match": "I could not find a sufficiently relevant passage in the uploaded documents. Try using important terms from the chapter, or ask your teacher.",
        "hint": "Let's think it through. Read the passages below and identify the key idea. Try explaining it in your own words.",
        "limitations": "Prototype limitations",
        "limits": "This is an MVP, not a production school platform. Scanned PDFs need OCR. Keyword retrieval is a simple baseline. The role selector is not real authentication. No native mobile app, offline AI, verified 10-chapter Rwanda curriculum corpus, teacher evaluation, or measured model comparison is included. Kinyarwanda output must be reviewed by a fluent speaker and teacher. Do not enter identifying information about minors.",
        "api": "Gemini API key (optional)",
        "model": "Gemini model name",
        "clear": "Clear conversation",
        "source": "Relevant source excerpts",
        "cost": "Monthly usage estimate",
        "students": "Number of students",
        "per": "Questions per student per month",
        "costnote": "This estimates question volume, not API cost. Actual cost depends on the selected model and token usage; check current provider pricing.",
        "demo": "Demonstration notice: upload curriculum-approved material that you are authorized to use.",
        "apihelp": "For Streamlit Cloud, add GOOGLE_API_KEY under App settings → Secrets. Never commit an API key to GitHub.",
        "welcome": "Upload a PDF, then ask a question. The tutor retrieves matching passages and displays page references.",
        "ready": "Document search is ready",
        "ready_desc": "Your PDF has been processed for keyword-based retrieval.",
        "gemini_on": "Gemini API key detected. AI answer mode will be attempted; if access fails, the app switches to document-only mode.",
        "gemini_off": "Free demonstration mode: document search and source excerpts work without Gemini.",
        "gemini_error": "Gemini is unavailable or returned an error. Switching to free document demonstration mode.",
        "demo_title": "Document-based demonstration mode",
        "demo_desc": "Gemini is not being used for this answer. The passages below were retrieved from your uploaded material. This mode displays source evidence rather than inventing an AI-generated explanation.",
        "no_text": "No selectable text was found. This PDF may be scanned and will need OCR before it can be searched.",
        "pdf_error": "The PDF could not be read",
        "mode": "Operating mode",
        "security": "Never enter names, phone numbers, addresses or other personal data about minors.",
        "cost_volume": "Estimated questions / month",
        "profile": "Demonstration profile",
    },
    "Kinyarwanda": {
        "tag": "Umufasha wiga ukoresheje inyandiko z'ishuri",
        "upload": "Shyiraho inyandiko zo kwiga (PDF)",
        "question": "Andika ikibazo cyawe",
        "role": "Uruhare rwo kwerekana",
        "subject": "Isomo",
        "level": "Umwaka w'amashuri",
        "language": "Ururimi rw'igisubizo",
        "no_docs": "Shyiraho nibura inyandiko imwe ya PDF irimo inyandiko zisomeka.",
        "no_match": "Ntabwo nabonye igice gihuye neza n'ikibazo mu nyandiko washyizemo. Gerageza gukoresha amagambo ari mu gitabo cyangwa ubaze umwarimu wawe.",
        "hint": "Reka tubanze dutekereze. Soma ibice by'inyandiko biri hasi, ushake igitekerezo cy'ingenzi, hanyuma ugerageze kugisobanura mu magambo yawe.",
        "limitations": "Imipaka y'uru rugero",
        "limits": "Uru ni urugero rw'ibanze, si porogaramu yuzuye y'ishuri. PDF zafotowe zisaba OCR. Gushakisha amagambo ni uburyo bworoshye. Guhitamo uruhare si uburyo nyabwo bwo kwemeza umwirondoro. Nta porogaramu ya mobile, AI idakenera internet, inyandiko 10 zemejwe, isuzuma ry'abarimu cyangwa igereranya rya models ririmo. Umuntu uzi Ikinyarwanda n'umwarimu bagomba kugenzura ibisubizo. Ntushyiremo amakuru aranga abana.",
        "api": "Urufunguzo rwa Gemini API (si ngombwa)",
        "model": "Izina rya Gemini model",
        "clear": "Siba ibiganiro",
        "source": "Ibice by'inyandiko byabonetse",
        "cost": "Ibarura ry'ikoreshwa rya buri kwezi",
        "students": "Umubare w'abanyeshuri",
        "per": "Ibibazo buri munyeshuri abaza mu kwezi",
        "costnote": "Iri barura ryerekana umubare w'ibibazo gusa, si ikiguzi cya API.",
        "demo": "Icyitonderwa: shyiraho inyandiko zemejwe kandi ufitiye uburenganzira bwo gukoresha.",
        "apihelp": "Kuri Streamlit Cloud, shyira GOOGLE_API_KEY muri App settings → Secrets. Ntushyire API key kuri GitHub.",
        "welcome": "Shyiraho PDF, hanyuma ubaze ikibazo. Porogaramu irashaka ibice bijyanye n'ikibazo kandi ikerekana paji.",
        "ready": "Gushakisha mu nyandiko biriteguye",
        "ready_desc": "PDF yawe yasuzumwe kugira ngo ibice bijyanye n'ikibazo biboneke.",
        "gemini_on": "Urufunguzo rwa Gemini API rwabonetse. Porogaramu izagerageza AI; nitidakora izakoresha inyandiko gusa.",
        "gemini_off": "Uburyo bw'ubuntu bwo kwerekana: gushakisha mu nyandiko no kwerekana ibice birakora nta Gemini.",
        "gemini_error": "Gemini ntiyashoboye gutanga igisubizo. Porogaramu irakomeza ikoresheje inyandiko gusa.",
        "demo_title": "Uburyo bushingiye ku nyandiko gusa",
        "demo_desc": "Gemini ntabwo iri gukoreshwa kuri iki gisubizo. Ibice biri hasi byabonetse mu nyandiko washyizemo. Ubu buryo bwerekana ibimenyetso biri mu gitabo aho guhimba ibisobanuro bya AI.",
        "no_text": "Nta nyandiko yasomeka yabonetse. PDF ishobora kuba yarafotowe kandi ikeneye OCR.",
        "pdf_error": "PDF ntiyashoboye gusomwa",
        "mode": "Uburyo bwo gukora",
        "security": "Ntushyiremo amazina, nimero za telefoni, aderesi cyangwa andi makuru aranga abana.",
        "cost_volume": "Ibibazo biteganyijwe buri kwezi",
        "profile": "Umwirondoro wo kwerekana",
    },
}

# -----------------------------
# Visual styling
# -----------------------------
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #f3f7fd 0%, #ffffff 58%);
    }
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
    }
    .hero {
        padding: 1.55rem 1.7rem;
        border-radius: 20px;
        background: linear-gradient(115deg, #142d5c 0%, #2458a6 58%, #4385c9 100%);
        color: white;
        margin-bottom: 1rem;
        box-shadow: 0 10px 28px rgba(26, 62, 115, .16);
    }
    .hero h1 {
        color: white;
        margin: 0 0 .35rem 0;
        font-size: 2.15rem;
    }
    .hero p {
        color: #e8f1ff;
        margin: 0;
        font-size: 1rem;
    }
    .profile-card {
        border: 1px solid #e5ebf5;
        border-radius: 15px;
        padding: .9rem 1.1rem;
        background: white;
        margin: .5rem 0 1rem 0;
        box-shadow: 0 4px 16px rgba(30, 55, 90, .04);
    }
    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #e7edf6;
        padding: 12px 15px;
        border-radius: 14px;
    }
    [data-testid="stSidebar"] {
        background: #f1f5fb;
        border-right: 1px solid #e2e9f3;
    }
    div.stButton > button {
        border-radius: 10px;
        border: 1px solid #cbd8eb;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------
# Helper functions
# -----------------------------
def get_secret(name):
    """Read a secret from Streamlit Secrets, then environment variables."""
    try:
        value = st.secrets.get(name)
        if value:
            return str(value).strip()
    except Exception:
        pass
    return os.getenv(name, "").strip()


def read_pdfs(files):
    """Extract selectable text from bundled and user-uploaded PDF pages."""
    pages = []
    for pdf_source in files or []:
        # UploadedFile has .name; bundled PDFs are filesystem paths.
        filename = getattr(pdf_source, "name", os.path.basename(str(pdf_source)))
        reader = PdfReader(pdf_source)
        for page_number, page in enumerate(reader.pages, start=1):
            try:
                page_text = re.sub(r"\s+", " ", page.extract_text() or "").strip()
            except Exception:
                page_text = ""
            if page_text:
                pages.append({
                    "file": filename,
                    "page": page_number,
                    "text": page_text,
                })
    return pages
def make_chunks(pages, size=1100, overlap=150):
    """Split page text into overlapping searchable passages."""
    chunks = []
    for page in pages:
        start = 0
        while start < len(page["text"]):
            end = min(len(page["text"]), start + size)
            chunks.append({**page, "text": page["text"][start:end]})
            if end >= len(page["text"]):
                break
            start = max(start + 1, end - overlap)
    return chunks


STOP_WORDS = {
    "what", "which", "where", "when", "why", "how", "the", "and", "for",
    "from", "with", "that", "this", "are", "was", "were", "you", "your",
    "does", "explain", "please", "can", "could", "about", "according",
    "page", "using", "only", "give", "simple", "example", "define",
    "iki", "ikihe", "ese", "ute", "kuri", "kandi", "bya", "mu", "na",
}


def search_documents(question, chunks, limit=4):
    """Simple keyword retrieval baseline; returns ranked passages."""
    terms = [
        word.lower()
        for word in re.findall(r"[A-Za-zÀ-ÿ0-9']+", question)
        if len(word) > 2 and word.lower() not in STOP_WORDS
    ]
    if not terms:
        return []

    scored = []
    for chunk in chunks:
        text_lower = chunk["text"].lower()
        score = sum(text_lower.count(term) for term in terms)
        if score > 0:
            scored.append((score, chunk))

    scored.sort(key=lambda item: item[0], reverse=True)
    return scored[:limit]


def build_prompt(question, matches, response_language):
    """Build a source-constrained tutoring prompt for Gemini."""
    excerpts = "\n\n".join(
        f"[SOURCE: {item['file']} | PAGE: {item['page']}]\n{item['text']}"
        for _, item in matches
    )
    language = (
        "Kinyarwanda"
        if response_language == "Kinyarwanda"
        else "English"
    )
    return f"""You are a supportive secondary-school tutor. Answer in {language}.
Use ONLY the source excerpts below for factual claims. If the answer is absent, say so.
Begin with a short hint or guiding question before explaining. Be age-appropriate.
Never invent facts, formulas or page numbers. Cite factual claims as [Source: filename, page N].
Question: {question}
SOURCE EXCERPTS:
{excerpts}"""


def ask_gemini(question, matches, response_language, api_key, model_name):
    """Generate an answer with Gemini; raise an error if unavailable."""
    if genai is None:
        raise RuntimeError("The google-genai package is not installed.")

    client = genai.Client(api_key=api_key)
    result = client.models.generate_content(
        model=model_name,
        contents=build_prompt(question, matches, response_language),
    )
    answer = getattr(result, "text", None)

    if not answer or not answer.strip():
        raise RuntimeError("Gemini returned an empty response.")

    return answer.strip()


def show_document_only_answer(matches, t):
    """Display retrieved evidence when Gemini is unavailable."""
    st.info(
        f"**{t['demo_title']}**\n\n{t['demo_desc']}"
    )
    st.markdown(f"**Study guidance**")
    st.write(t["hint"])
    for score, item in matches:
        st.markdown(
            f"**{html.escape(item['file'])} — page {item['page']}**"
            f" · relevance score: {score}"
        )
        st.write(item["text"][:1800])
        st.divider()


# -----------------------------
# Sidebar: retain all existing selectors
# -----------------------------
with st.sidebar:
    st.markdown("## 📘 IndabaX AI Tutor")

    ui_language = st.selectbox(
        "Interface / Uburyo",
        ["English", "Kinyarwanda"],
    )
    t = TEXT[ui_language]

    role = st.selectbox(
        t["role"],
        ["Student", "Teacher", "Administrator (demo only)"],
    )
    subject = st.selectbox(
        t["subject"],
        ["Mathematics", "Science", "ICT", "Other"],
    )
    level = st.selectbox(
        t["level"],
        ["S1", "S2", "S3", "S4", "S5", "S6"],
    )
    response_language = st.selectbox(
        t["language"],
        ["English", "Kinyarwanda"],
    )

    st.divider()
    st.subheader(t["api"])

    api_key = get_secret("GOOGLE_API_KEY")
    st.caption(t["apihelp"])

    model_name = st.text_input(
        t["model"],
        "gemini-3.5-flash-lite",
    )

    if api_key and genai is not None:
        st.success(t["gemini_on"])
    else:
        st.info(t["gemini_off"])

    st.caption(t["security"])

# Refresh translated strings after sidebar language selection.
t = TEXT[ui_language]

# -----------------------------
# Main interface
# -----------------------------
st.markdown(
    f"""
    <div class="hero">
        <h1>📘 IndabaX AI Tutor</h1>
        <p>{html.escape(t['tag'])} &nbsp; • &nbsp; Rwanda secondary education</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.info(t["demo"])

st.markdown(
    f"""
    <div class="profile-card">
        <strong>📚 {html.escape(subject)} · {html.escape(level)}</strong><br>
        <span style="color:#63738b;">
            {html.escape(t['profile'])}: {html.escape(role)}
            &nbsp; • &nbsp;
            {html.escape(t['language'])}: {html.escape(response_language)}
        </span>
    </div>
    """,
    unsafe_allow_html=True,
)

uploads = st.file_uploader(
    t["upload"],
    type=["pdf"],
    accept_multiple_files=True,
    help="The official S1 Mathematics Student's Book is loaded automatically. You may add other PDFs here.",
)

# Automatically load the REB S1 manual bundled in the GitHub repository.
# Evaluators can still upload additional PDFs; all documents are searchable together.
DEFAULT_MANUAL_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "assets",
    "S1 Math SB F 2026-2027.pdf",
)
pdf_sources = []
default_manual_available = os.path.isfile(DEFAULT_MANUAL_PATH)
if default_manual_available:
    pdf_sources.append(DEFAULT_MANUAL_PATH)
if uploads:
    pdf_sources.extend(uploads)

pages = []
pdf_read_error = None

if pdf_sources:
    try:
        pages = read_pdfs(pdf_sources)
    except Exception as error:
        pdf_read_error = str(error)

chunks = make_chunks(pages)

if default_manual_available:
    st.caption("📘 Default learning material loaded automatically: Mathematics — S1 (REB, 2026). You can still upload additional PDFs above.")
else:
    st.warning("The bundled S1 manual was not found. Add assets/S1 Math SB F 2026-2027.pdf to the GitHub repository.")

metric_a, metric_b, metric_c = st.columns(3)
metric_a.metric("PDF files", len(pdf_sources))
metric_b.metric("Readable pages", len(pages))
metric_c.metric("Searchable chunks", len(chunks))

if pdf_read_error:
    st.error(f"{t['pdf_error']}: {pdf_read_error}")
elif uploads and not pages:
    st.warning(t["no_text"])
elif pages:
    st.success(f"**{t['ready']}** — {t['ready_desc']}")

if "history" not in st.session_state:
    st.session_state.history = []

button_col, status_col = st.columns([1, 3])

with button_col:
    if st.button(t["clear"], use_container_width=True):
        st.session_state.history = []
        st.rerun()

with status_col:
    if api_key and genai is not None:
        st.caption(f"🟢 {t['mode']}: Gemini AI (fallback enabled)")
    else:
        st.caption(f"🔵 {t['mode']}: Free document demonstration")

st.subheader(t["welcome"])

# Display previous conversation messages.
for message in st.session_state.history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input(t["question"])

if question:
    st.session_state.history.append({
        "role": "user",
        "content": question,
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        if not chunks:
            answer = t["no_docs"]
            st.warning(answer)

        else:
            matches = search_documents(question, chunks)

            if not matches:
                answer = t["no_match"]
                st.warning(answer)

            else:
                gemini_succeeded = False
                answer = ""

                # First attempt Gemini, if configured.
                if api_key and genai is not None:
                    try:
                        answer = ask_gemini(
                            question,
                            matches,
                            response_language,
                            api_key,
                            model_name,
                        )
                        st.markdown(answer)
                        gemini_succeeded = True
                    except Exception:
                        st.warning(t["gemini_error"])

                # If Gemini is unavailable or fails, show retrieved evidence.
                if not gemini_succeeded:
                    show_document_only_answer(matches, t)
                    answer = (
                        f"**{t['demo_title']}**\n\n"
                        f"{t['hint']}\n\n"
                        + "\n\n".join(
                            f"**Source: {item['file']}, page {item['page']}**\n"
                            f"{item['text'][:900]}"
                            for _, item in matches
                        )
                    )

                # Sources are displayed in a separate expandable section too.
                with st.expander(t["source"]):
                    for score, item in matches:
                        st.markdown(
                            f"**{item['file']} — page {item['page']}**"
                            f" · relevance score: {score}"
                        )
                        st.write(item["text"][:1200])

        st.session_state.history.append({
            "role": "assistant",
            "content": answer,
        })

# -----------------------------
# Monthly usage volume estimator
# -----------------------------
st.divider()
st.subheader(t["cost"])

cost_col1, cost_col2 = st.columns(2)

student_count = cost_col1.number_input(
    t["students"],
    min_value=1,
    max_value=1_000_000,
    value=10_000,
    step=100,
)

questions_per_student = cost_col2.number_input(
    t["per"],
    min_value=1,
    max_value=10_000,
    value=20,
    step=1,
)

st.metric(
    t["cost_volume"],
    f"{int(student_count * questions_per_student):,}",
)

st.caption(t["costnote"])

# -----------------------------
# Limitations and responsible use
# -----------------------------
st.divider()
st.subheader(t["limitations"])
st.warning(t["limits"])
st.caption(
    "The role selector is a UI demonstration only; "
    "it is not authentication or authorization."
)

