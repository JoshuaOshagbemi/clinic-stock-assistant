from dotenv import load_dotenv
from google import genai
from google.genai import types
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

load_dotenv()  # reads the key from .env

with open("guidelines.txt", encoding="utf-8") as file:
    sections = [s.strip() for s in file.read().split("\n\n") if s.strip()]

vectorizer = TfidfVectorizer(stop_words="english")
section_vectors = vectorizer.fit_transform(sections)


def find_sections(question, limit=2):
    scores = cosine_similarity(vectorizer.transform([question]), section_vectors)[0]
    ranked = sorted(range(len(sections)), key=lambda i: scores[i], reverse=True)
    return [sections[i] for i in ranked[:limit] if scores[i] > 0]


def answer(question):
    found = find_sections(question)
    if not found:
        return "I can't find that in the guidelines. Please ask a pharmacist."
    context = "\n".join(found)
    prompt = (
        "Answer using only these guidelines. If they don't answer the question, "
        "say you don't know.\n\n"
        f"Guidelines:\n{context}\n\nQuestion: {question}"
    )
    client = genai.Client(http_options=types.HttpOptions(timeout=60_000))  # 60 seconds
    print("Thinking...")
    try:
        reply = client.models.generate_content(
            model="gemini-3.5-flash-lite", contents=prompt
        )
    except Exception as error:
        return f"The AI service failed: {type(error).__name__}. Please try again."
    return f"{reply.text}\n\nGuidelines checked: {', '.join(s.split(':')[0] for s in found)}"


if __name__ == "__main__":
    while True:
        question = input("\nAsk a question (or type quit): ")
        if question.lower() == "quit":
            break
        print(answer(question))