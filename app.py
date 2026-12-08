import os, re
import streamlit as st
from pypdf import PdfReader

try:
    from google import genai
except Exception:
    genai = None

st.set_page_config(page_title="IndabaX AI Tutor", page_icon="📘", layout="wide")

TEXT = {
"English": {
"title":"IndabaX AI Tutor", "tag":"A document-grounded learning assistant for secondary students",
"upload":"Upload learning documents (PDF)", "question":"Ask your question", "role":"Demo role",
"subject":"Subject", "level":"Level / class", "language":"Response language",
"no_docs":"Upload at least one text-based PDF to ask questions about your learning materials.",
"no_match":"I could not find relevant information in the uploaded documents. Please check the chapter or ask your teacher.",
"hint":"Let's think it through. First, read the relevant excerpts and identify the key idea. Try explaining it in your own words.",
"limitations":"Prototype limitations",
"limits":"This is an MVP, not a production school platform. Scanned PDFs need OCR. Keyword retrieval is a simple baseline. The role selector is not real authentication. No native mobile app, offline AI, verified 10-chapter Rwanda curriculum corpus, teacher evaluation, or measured model comparison is included. Kinyarwanda output must be reviewed by a fluent speaker and teacher. Do not enter identifying information about minors.",
"api":"Gemini API key (optional)", "model":"Gemini model name", "clear":"Clear conversation",
"source":"Relevant source excerpts", "cost":"Monthly usage estimate", "students":"Number of students",
"per":"Questions per student per month", "costnote":"This estimates question volume, not API cost. Actual cost depends on the selected model and token usage; check current provider pricing.",
"demo":"Demonstration notice: no official Rwanda Education Board textbook is bundled. Upload curriculum-approved material that you are authorized to use.",
"apihelp":"For Streamlit Cloud, add GOOGLE_API_KEY under App Settings → Secrets. Never commit an API key to GitHub.",
"welcome":"Upload a PDF, then ask a question. The tutor retrieves matching passages and displays page references."
},
"Kinyarwanda": {
"title":"IndabaX AI Tutor", "tag":"Umufasha wiga ukoresheje inyandiko z'ishuri",
"upload":"Shyiraho inyandiko zo kwiga (PDF)", "question":"Andika ikibazo cyawe", "role":"Uruhare rwo kwerekana",
"subject":"Isomo", "level":"Umwaka w'amashuri", "language":"Ururimi rw'igisubizo",
"no_docs":"Shyiraho nibura inyandiko imwe ya PDF irimo inyandiko zisomeka.",
"no_match":"Ntabwo nabonye amakuru ajyanye n'iki kibazo mu nyandiko washyizemo. Reba isomo cyangwa ubaze umwarimu wawe.",
"hint":"Reka tubanze dutekereze. Soma ibice by'inyandiko biri hasi, ushake igitekerezo cy'ingenzi, hanyuma ugerageze kugisobanura mu magambo yawe.",
"limitations":"Imipaka y'uru rugero",
"limits":"Uru ni urugero rw'ibanze, si porogaramu yuzuye y'ishuri. PDF zafotowe zisaba OCR. Gushakisha amagambo ni uburyo bworoshye. Guhitamo uruhare si uburyo nyabwo bwo kwemeza umwirondoro. Nta porogaramu ya mobile, AI idakenera internet, inyandiko 10 zemejwe, isuzuma ry'abarimu cyangwa igereranya rya models ririmo. Umuntu uzi Ikinyarwanda n'umwarimu bagomba kugenzura ibisubizo. Ntushyiremo amakuru aranga abana.",
"api":"Urufunguzo rwa Gemini API (si ngombwa)", "model":"Izina rya Gemini model", "clear":"Siba ibiganiro",
"source":"Ibice by'inyandiko byabonetse", "cost":"Ibarura ry'ikoreshwa", "students":"Umubare w'abanyeshuri",
"per":"Ibibazo buri munyeshuri abaza mu kwezi", "costnote":"Iri barura ryerekana umubare w'ibibazo gusa, si ikiguzi cya API.",
"demo":"Icyitonderwa: nta gitabo cya Rwanda Education Board cyashyizwemo. Shyiraho inyandiko zemejwe kandi ufitiye uburenganzira bwo gukoresha.",
"apihelp":"Kuri Streamlit Cloud, shyira GOOGLE_API_KEY muri Settings → Secrets. Ntushyire API key kuri GitHub.",
"welcome":"Shyiraho PDF, hanyuma ubaze ikibazo. Porogaramu irashaka ibice bijyanye n'ikibazo kandi ikerekana paji."
}}

def secret(key):
    try: return st.secrets.get(key)
    except Exception: return os.getenv(key)

def read_pdfs(files):
    pages=[]
    for f in files or []:
        reader=PdfReader(f)
        for n,p in enumerate(reader.pages,1):
            try: txt=re.sub(r"\s+"," ",p.extract_text() or "").strip()
            except Exception: txt=""
            if txt: pages.append({"file":f.name,"page":n,"text":txt})
    return pages

def chunks_from(pages, size=1000, overlap=120):
    out=[]
    for p in pages:
        start=0
        while start<len(p["text"]):
            end=min(len(p["text"]),start+size)
            out.append({**p,"text":p["text"][start:end]})
            if end==len(p["text"]): break
            start=max(start+1,end-overlap)
    return out

STOP={"what","which","where","when","why","how","the","and","for","from","with","that","this","are","was","were","you","your","does","explain","please","can","could","about","iki","ikihe","ese","ute","kuri","kandi","bya","mu","na"}
def search(q,chunks):
    terms=[x.lower() for x in re.findall(r"[A-Za-zÀ-ÿ0-9']+",q) if len(x)>2 and x.lower() not in STOP]
    scored=[]
    for c in chunks:
        low=c["text"].lower()
        score=sum(low.count(term) for term in terms)
        if score: scored.append((score,c))
    return sorted(scored,key=lambda x:x[0],reverse=True)[:4]

def generate(q, matches, language, key, model):
    context="\n\n".join(f"[SOURCE: {m['file']} | PAGE: {m['page']}]\n{m['text']}" for _,m in matches)
    lang="Kinyarwanda" if language=="Kinyarwanda" else "English"
    prompt=f"""You are a supportive secondary-school tutor. Answer in {lang}.
Use ONLY the source excerpts below for factual claims. If the answer is absent, say so.
Begin with a short hint or guiding question before explaining. Be age-appropriate.
Never invent facts, formulas or page numbers. Cite factual claims as [Source: filename, page N].
Question: {q}
SOURCE EXCERPTS:
{context}"""
    client=genai.Client(api_key=key)
    result=client.models.generate_content(model=model,contents=prompt)
    return result.text or "The model returned an empty response."

st.title("📘 IndabaX AI Tutor")
st.caption("Rwanda secondary education • Document-grounded learning prototype")
st.info("Prototype for evaluation only. Use curriculum-approved documents and teacher supervision.")

with st.sidebar:
    ui=st.selectbox("Interface / Uburyo",["English","Kinyarwanda"])
    t=TEXT[ui]
    role=st.selectbox(t["role"],["Student","Teacher","Administrator (demo only)"])
    subject=st.selectbox(t["subject"],["Mathematics","Science","ICT","Other"])
    level=st.selectbox(t["level"],["S1","S2","S3","S4","S5","S6"])
    response_lang=st.selectbox(t["language"],["English","Kinyarwanda"])
    st.divider()
    st.subheader(t["api"])
    key=secret("GOOGLE_API_KEY")
    st.caption(t["apihelp"])
    model=st.text_input(t["model"],"gemini-2.5-flash")
    if key: st.success("Gemini API key detected.")
    else: st.warning("No API key: source-retrieval demo mode.")
    st.caption("Never enter names, phone numbers, addresses or other personal data about minors.")

t=TEXT[ui]
st.write(t["tag"])
st.warning(t["demo"])
uploads=st.file_uploader(t["upload"],type=["pdf"],accept_multiple_files=True)
pages=[]
if uploads:
    try: pages=read_pdfs(uploads)
    except Exception as e: st.error(f"PDF reading error: {e}")
chunks=chunks_from(pages)
a,b,c=st.columns(3)
a.metric("PDF files",len(uploads or [])); b.metric("Readable pages",len(pages)); c.metric("Searchable chunks",len(chunks))
if uploads and not pages:
    st.warning("No selectable text found. Scanned PDFs need OCR before they can be searched.")

if "history" not in st.session_state: st.session_state.history=[]
if st.button(t["clear"]): st.session_state.history=[]; st.rerun()
st.subheader(t["welcome"])
for item in st.session_state.history:
    with st.chat_message(item["role"]): st.markdown(item["content"])
q=st.chat_input(t["question"])
if q:
    st.session_state.history.append({"role":"user","content":q})
    with st.chat_message("user"): st.markdown(q)
    with st.chat_message("assistant"):
        if not chunks:
            answer=t["no_docs"]; st.warning(answer)
        else:
            found=search(q,chunks)
            if not found:
                answer=t["no_match"]; st.warning(answer)
            elif key and genai:
                try:
                    answer=generate(q,found,response_lang,key,model); st.markdown(answer)
                except Exception as e:
                    answer=t["hint"]+"\n\n"+t["no_match"]
                    st.warning(f"Gemini request failed; showing safe fallback. {e}")
                    st.markdown(answer)
            else:
                answer=t["hint"]+"\n\n"+t["no_match"]
                st.markdown(answer)
            if found:
                with st.expander(t["source"]):
                    for score,m in found:
                        st.markdown(f"**{m['file']} — page {m['page']}** · match score {score}")
                        st.write(m["text"][:1200])
        st.session_state.history.append({"role":"assistant","content":answer})

st.divider()
st.subheader(t["cost"])
x,y=st.columns(2)
n=x.number_input(t["students"],1,1000000,10000,100)
qnum=y.number_input(t["per"],1,10000,20,1)
st.metric("Estimated questions / month",f"{int(n*qnum):,}")
st.caption(t["costnote"])
st.divider()
st.subheader(t["limitations"])
st.warning(t["limits"])
st.caption("The role selector is a UI demonstration only; it is not authentication or authorization.")
