"""Scikit-learn TF-IDF + Cosine Similarity Course Recommendation Engine."""
from typing import Dict, List
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


LEVEL_ORDER = {"beginner": 0, "intermediate": 1, "advanced": 2}


def recommend_courses(
    student_interests: str,
    learning_goals: str,
    skill_level: str,
    weak_topics: List[str],
    courses: List[Dict],
    enrolled_course_ids: set[int],
    top_n: int = 4,
) -> List[Dict]:
    """
    Rank courses for a student using TF-IDF cosine similarity + skill-gap & level alignment.
    Excludes already-enrolled courses to avoid duplicate recommendations.
    """
    candidate_courses = [c for c in courses if c["id"] not in enrolled_course_ids and c.get("is_published", True)]
    if not candidate_courses:
        return []

    weak_text = " ".join(weak_topics)
    student_query = f"{student_interests} {learning_goals} {weak_text} {skill_level}".strip()
    if not student_query:
        student_query = "python programming machine learning"

    corpus = [student_query] + [
        f"{c['title']} {c['category']} {c['tags']} {c['description']} {c['level']}"
        for c in candidate_courses
    ]

    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(corpus)
    similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

    student_lvl = LEVEL_ORDER.get(skill_level.lower(), 0)
    scored: List[Dict] = []

    for idx, course in enumerate(candidate_courses):
        sim_score = float(similarities[idx])
        course_lvl = LEVEL_ORDER.get(course["level"].lower(), 0)
        level_diff = abs(course_lvl - student_lvl)
        level_bonus = 0.25 if level_diff == 0 else (0.10 if level_diff == 1 else 0.0)

        # Boost if course matches any weak topic
        course_text_lower = f"{course['title']} {course['category']} {course['tags']}".lower()
        matched_weak = [t for t in weak_topics if t.lower() in course_text_lower]
        weak_bonus = 0.20 * len(matched_weak)

        total_score = round(min(0.99, sim_score + level_bonus + weak_bonus), 4)

        reasons = []
        if matched_weak:
            reasons.append(f"Addresses your weak topic(s): {', '.join(matched_weak)}")
        if level_diff == 0:
            reasons.append(f"Matches your {skill_level} skill level")
        if sim_score > 0.1:
            reasons.append("Aligns with your stated interests and learning goals")
        if not reasons:
            reasons.append("Recommended to broaden your core technical foundation")

        scored.append(
            {
                "course_id": course["id"],
                "score": total_score,
                "reason": ". ".join(reasons) + ".",
            }
        )

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_n]
