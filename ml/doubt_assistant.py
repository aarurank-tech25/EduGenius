"""Context-aware AI Doubt Assistant with configurable external API + local NLP fallback."""
from typing import List, Tuple
import httpx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


LOCAL_KNOWLEDGE_BASE = [
    (
        "python dictionary list tuple set data structure lookup",
        "In Python, a **dictionary** (`dict`) uses a hash table for O(1) average-case key lookup, whereas a **list** is an ordered, mutable sequence with O(n) search. A **tuple** is immutable, and a **set** stores unique elements with O(1) membership testing.",
    ),
    (
        "machine learning train test split overfitting cross validation",
        "Splitting your dataset into **training** and **test** sets prevents data leakage and measures how well your model generalizes to unseen data. Use **k-fold cross-validation** (`cross_val_score`) for more reliable evaluation on smaller datasets.",
    ),
    (
        "precision recall f1 score classification metrics",
        "**Precision** measures how many predicted positives were actually positive (`TP / (TP + FP)`). **Recall** measures how many actual positives were caught (`TP / (TP + FN)`). The **F1-score** is their harmonic mean.",
    ),
    (
        "sql foreign key primary key index normalization database",
        "A **PRIMARY KEY** uniquely identifies each row in a table, while a **FOREIGN KEY** enforces referential integrity by linking to a primary key in another table. Adding **indexes** on frequently filtered or joined columns speeds up `SELECT` queries.",
    ),
    (
        "react usestate useeffect typescript props hooks",
        "In React, `useState` manages local component state and triggers re-renders on update, while `useEffect` synchronizes with external systems (API calls, subscriptions). With TypeScript, define an `interface` for component props to catch type errors at compile time.",
    ),
]


async def get_ai_response(
    user_message: str,
    topic: str,
    history: List[dict],
    ai_provider: str = "openai",
    openai_api_key: str = "",
    openai_model: str = "gpt-4o-mini",
    gemini_api_key: str = "",
    gemini_model: str = "gemini-2.0-flash",
) -> Tuple[str, str]:
    """
    Returns (response_text, provider_used).
    Uses external AI provider if API key is configured; otherwise uses local TF-IDF fallback.
    """
    system_prompt = (
        f"You are EduGenius AI Tutor. Help the student understand concepts clearly and concisely. "
        f"Current topic context: {topic}."
    )

    if ai_provider == "openai" and openai_api_key:
        try:
            messages = [{"role": "system", "content": system_prompt}]
            for msg in history[-6:]:
                messages.append({"role": msg["role"], "content": msg["content"]})
            messages.append({"role": "user", "content": user_message})

            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {openai_api_key}"},
                    json={"model": openai_model, "messages": messages, "temperature": 0.4},
                )
                resp.raise_for_status()
                data = resp.json()
                return data["choices"][0]["message"]["content"], f"openai:{openai_model}"
        except Exception:
            pass

    if ai_provider == "gemini" and gemini_api_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{gemini_model}:generateContent?key={gemini_api_key}"
            prompt_text = f"{system_prompt}\n\nStudent question: {user_message}"
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    url,
                    json={"contents": [{"parts": [{"text": prompt_text}]}]},
                )
                resp.raise_for_status()
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return text, f"gemini:{gemini_model}"
        except Exception:
            pass

    # Local Algorithmic Fallback (TF-IDF similarity against curated knowledge base)
    kb_docs = [doc for doc, _ in LOCAL_KNOWLEDGE_BASE]
    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform([f"{topic} {user_message}"] + kb_docs)
    sims = cosine_similarity(matrix[0:1], matrix[1:]).flatten()
    best_idx = int(sims.argmax())
    best_score = float(sims[best_idx])

    if best_score >= 0.12:
        answer = LOCAL_KNOWLEDGE_BASE[best_idx][1]
    else:
        answer = (
            f"Great question about **{topic}**! Here is a structured way to approach it:\n\n"
            f"1. **Break down the core concept**: Identify the inputs, outputs, and rules involved.\n"
            f"2. **Practice with a small example**: Test your understanding on a minimal case.\n"
            f"3. **Review related lessons**: Check your personalized learning path for guided exercises on {topic}."
        )

    return answer, "local-fallback"
