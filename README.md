# Smart Document Assistant (RAG)

Chat with your PDF / DOCX / TXT files and get answers with **source-page citations**.

**Stack:** Python, Groq API (GPT-OSS 120B), FastEmbed (local embeddings), FAISS, Streamlit, pypdf, python-docx

## How it works
1. **Parse** files page by page (so citations are accurate)
2. **Chunk** text into overlapping windows (configurable size/overlap)
3. **Embed** chunks locally with `BAAI/bge-small-en-v1.5` (FastEmbed), store in a FAISS cosine-similarity index
4. **Retrieve** top-k chunks for a question
5. **Generate** an answer with GPT-OSS 120B on Groq, constrained to the retrieved context, citing `[file, p.N]`; says "I couldn't find that" when the answer isn't there

## Run
```bash
pip install -r requirements.txt
cp .env.example .env        # add your Groq key
streamlit run app.py
```

## Evaluate (get real numbers for your resume)
1. Put documents in `docs/`
2. Write 30-50 questions in `eval_questions.json` with hand-verified expected facts
3. Compare chunk sizes:
```bash
python evaluate.py --chunk-sizes 400 800 1200
```
Record the results table here:

| Chunk size | Retrieval hit rate | Answer accuracy |
|-----------:|-------------------:|----------------:|
| 400        |                    |                 |
| 800        |                    |                 |
| 1200       |                    |                 |

## Limitations
- Scanned PDFs need OCR (not included)
- Evaluation uses keyword matching, which is a rough proxy for correctness
- Index lives in memory; it is rebuilt each time you click "Process documents"

## Ideas to extend
Re-ranking, hybrid (BM25 + vector) search, persisting the FAISS index, deployment on Streamlit Cloud.
