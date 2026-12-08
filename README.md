# IndabaX AI Tutor — MVP prototype

A small Streamlit prototype for a document-grounded tutor for Rwanda secondary-school learning materials.

## What works
- Streamlit web interface.
- Upload text-based PDF documents.
- Extract text page by page and retrieve relevant passages using keyword matching.
- Display source filename and page number.
- Hint-first tutoring prompt when the optional Gemini API is configured.
- English/Kinyarwanda interface and response-language selection.
- Monthly question-volume calculator (10,000 learners × 20 questions = 200,000 questions/month).

## Run on Windows 11
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open the local URL shown in PowerShell, normally http://localhost:8501.

## Optional Gemini API
In Streamlit Community Cloud, open app Settings → Secrets and add:
```toml
GOOGLE_API_KEY = "YOUR_KEY"
```
Never commit API keys to GitHub. The default model name is editable in the sidebar; use a model currently enabled for your API project.

## Deploy
1. Create a GitHub repository.
2. Upload all files in this project; `app.py` must be at the repository root.
3. Visit https://share.streamlit.io and sign in with GitHub.
4. Create app; select repository, branch `main`, and file path `app.py`.
5. Deploy and copy the generated `*.streamlit.app` URL.

## Important limitations — be transparent
This is an MVP, not a completed production education platform.
- No official Rwanda Education Board book is bundled. Upload only authorized, current curriculum materials.
- Scanned PDFs need OCR; this app extracts selectable text only.
- Retrieval is keyword-based, not a full semantic vector database.
- Without a Gemini API key, the app is in retrieval demonstration mode and does not generate an AI answer.
- Kinyarwanda output requires review by a fluent speaker and teacher.
- The role selector is only a visual demonstration; there is no real authentication or access control.
- No native mobile app, offline AI model, verified 10-chapter corpus, teacher evaluation, 30-question benchmark, red-team results, or measured model comparison is included.
- Do not enter identifying information about minors.

## Suggested demo
1. Upload one teacher-approved mathematics PDF.
2. Ask a question answered in the document.
3. Expand the source excerpts and verify the page number.
4. If Gemini is configured, inspect the generated answer and verify every citation.
5. Ask a question absent from the document and check that the tutor abstains.
