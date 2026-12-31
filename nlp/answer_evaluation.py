
import re
from difflib import SequenceMatcher


STOP_WORDS = {
    "the", "a", "an", "is", "are", "was", "were",
    "of", "to", "in", "on", "for", "from", "and",
    "or", "with", "it", "this", "that", "be", "by",
    "as", "at", "which", "who", "what", "how",
    "why", "when", "where", "can", "could", "should"
}


def normalize_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def get_keywords(text):
    words = normalize_text(text).split()

    return {
        word for word in words
        if word not in STOP_WORDS and len(word) > 2
    }


def evaluate_answer(student_answer, expected_answer, key_points):

    student_answer = student_answer.strip()

    if not student_answer:
        return {
            "score": 0,
            "correctness": "No answer provided",
            "missing_points": key_points,
            "suggestions": ["Please write an answer before submitting."],
            "improved_answer": expected_answer
        }

    student_keywords = get_keywords(student_answer)

    expected_keywords = get_keywords(expected_answer)

    if expected_keywords:
        similarity = (
            len(student_keywords.intersection(expected_keywords))
            / len(expected_keywords)
        ) * 100
    else:
        similarity = 0

    similarity = round(similarity)

    missing_points = []

    for point in key_points:
        point_keywords = get_keywords(point)

        if not point_keywords:
            continue

        overlap = student_keywords.intersection(point_keywords)

        coverage = len(overlap) / len(point_keywords)

        if coverage < 0.5:
            missing_points.append(point)

    if similarity >= 80:
        correctness = "Very Good"
    elif similarity >= 60:
        correctness = "Good"
    elif similarity >= 40:
        correctness = "Needs Improvement"
    else:
        correctness = "Incomplete Answer"

    suggestions = []

    if missing_points:
        suggestions.append(
            "Include the missing important points in your answer."
        )

    if similarity < 60:
        suggestions.append(
            "Review the textbook and include more relevant information."
        )

    if len(student_answer.split()) < 10:
        suggestions.append(
            "Add more explanation to make your answer complete."
        )

    if not suggestions:
        suggestions.append(
            "Good work! Continue practising to improve your answers."
        )

    return {
        "score": similarity,
        "correctness": correctness,
        "missing_points": missing_points,
        "suggestions": suggestions,
        "improved_answer": expected_answer
    }
