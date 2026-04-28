from sklearn.feature_extraction.text import TfidfVectorizer
import PyPDF2

import pdfplumber

def extract_text(file_path):
    text = ""

    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    return text


def process_pdf(file_path):
    text = extract_text(file_path)

    # Simple chunking
    chunks = [text[i:i+500] for i in range(0, len(text), 500)]

    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform(chunks)

    return {
        "chunks": chunks,
        "vectorizer": vectorizer,
        "vectors": vectors
    }


def get_relevant_context(db, query):
    query_vec = db["vectorizer"].transform([query])
    
    scores = (db["vectors"] * query_vec.T).toarray()

    top_indices = scores.argsort(axis=0)[-3:].flatten()

    context = "\n".join([db["chunks"][i] for i in top_indices])

    return context