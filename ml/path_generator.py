"""Personalized Learning Path Generator based on skill gaps and assessment performance."""
from typing import Dict, List


def generate_learning_path_items(
    skill_level: str,
    weak_topics: List[str],
    strong_topics: List[str],
    courses: List[Dict],
) -> List[Dict]:
    """
    Build an ordered learning roadmap (beginner -> intermediate -> advanced)
    prioritizing weak topics first, then reinforcing core skills.
    """
    items: List[Dict] = []
    seen_topics: set[str] = set()
    order_idx = 1

    # 1. Prioritize weak topics first
    for topic in weak_topics:
        t_clean = topic.strip()
        if not t_clean or t_clean.lower() in seen_topics:
            continue
        seen_topics.add(t_clean.lower())
        matched_course = next(
            (c for c in courses if t_clean.lower() in f"{c['title']} {c['category']} {c['tags']}".lower()),
            None,
        )
        items.append(
            {
                "topic": t_clean,
                "level": "beginner" if skill_level == "beginner" else "intermediate",
                "course_id": matched_course["id"] if matched_course else None,
                "reason": f"Identified as a skill gap from your assessment. Focus here to build confidence.",
                "status": "pending",
                "order_index": order_idx,
            }
        )
        order_idx += 1

    # 2. Add progression courses not yet covered
    level_sequence = ["beginner", "intermediate", "advanced"]
    for lvl in level_sequence:
        for c in courses:
            if c["level"].lower() != lvl:
                continue
            if any(item.get("course_id") == c["id"] for item in items):
                continue
            items.append(
                {
                    "topic": c["category"],
                    "level": c["level"],
                    "course_id": c["id"],
                    "reason": f"Structured {c['level']} progression in {c['category']}: {c['title']}.",
                    "status": "pending",
                    "order_index": order_idx,
                }
            )
            order_idx += 1

    return items
