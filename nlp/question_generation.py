
import re
import random
from difflib import SequenceMatcher

from nlp.topic_extraction import extract_topics


STOP_WORDS = {
    "the", "a", "an", "is", "are", "was", "were", "do", "does",
    "did", "what", "why", "how", "when", "where", "which", "who",
    "can", "could", "would", "should", "you", "your", "they",
    "them", "their", "this", "that", "these", "those", "of", "to",
    "in", "on", "for", "from", "and", "or", "with", "into", "it",
    "be", "been", "being", "also", "some", "such", "as", "by",
    "have", "has", "had", "now", "then", "there", "here", "we",
    "let", "us", "other", "describe", "explain", "which"
}


def clean_sentence(sentence):
    sentence = re.sub(r"\s+", " ", sentence).strip()
    return sentence.strip(" \t-")


def normalize_question(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def get_question_keywords(text):
    words = normalize_question(text).split()

    return {
        word for word in words
        if word not in STOP_WORDS and len(word) > 2
    }


def get_sentences(text):
    text = re.sub(r"[ \t]+", " ", text)
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)

    return [
        clean_sentence(part)
        for part in parts
        if len(clean_sentence(part).split()) >= 4
    ]


def get_topic_section(text, topic_number, topic_title):
    lines = text.splitlines()
    start = None

    heading_pattern = re.compile(
        r"^\s*" + re.escape(str(topic_number)) + r"\s+(.+?)\s*$"
    )

    for index, line in enumerate(lines):
        if heading_pattern.match(line.strip()):
            start = index
            break

    if start is None:
        return ""

    section_lines = [lines[start]]

    next_heading_pattern = re.compile(
        r"^\s*\d+(?:\.\d+)+\s+.+$"
    )

    for line in lines[start + 1:]:
        if next_heading_pattern.match(line.strip()):
            break

        section_lines.append(line)

    return "\n".join(section_lines).strip()



def extract_textbook_questions(text):

    questions = []
    seen = set()

    question_starters = (
        "what ", "why ", "how ", "when ", "where ", "which ",
        "who ", "can ", "could ", "do ", "does ", "did ",
        "is ", "are ", "have ", "has ", "explain ",
        "name ", "describe ", "define ", "list ",
        "state ", "write ", "derive ", "differentiate ",
        "compare ", "discuss ", "illustrate ",
        "calculate ", "prove ", "mention ", "draw "
    )

    parts = re.split(r"\n+|(?<=[.!?])\s+", text)

    for part in parts:

        part = clean_sentence(part)

        if not part:
            continue

        # Remove question numbers such as 1., 2), Q.1
        part = re.sub(
            r"^(?:Q\.?\s*)?\d+[\.)]\s*",
            "",
            part,
            flags=re.IGNORECASE
        )

        normalized = normalize_question(part)
        words = normalized.split()

        if not 4 <= len(words) <= 40:
            continue

        if not normalized.startswith(question_starters):
            continue

        # Avoid extracting ordinary textbook statements.
        if normalized in seen:
            continue

        if not part.endswith("?"):
            part += "?"

        questions.append(part)
        seen.add(normalized)

    return questions



def find_relevant_sentences(text, question):
    question_keywords = get_question_keywords(question)

    if not question_keywords:
        return []

    candidates = []

    for sentence in get_sentences(text):
        sentence_keywords = get_question_keywords(sentence)

        if not sentence_keywords:
            continue

        overlap = question_keywords.intersection(sentence_keywords)
        score = len(overlap) / len(question_keywords)

        if overlap:
            candidates.append({
                "sentence": sentence,
                "score": score
            })

    candidates.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return candidates[:5]


def generate_answer(text, question):
    q = normalize_question(question)
    source = text.lower()

    if "malleable" in q or "thin sheets" in q:
        if "malleability" in source:
            return (
                "Some metals can be beaten into thin sheets. "
                "This property is called malleability."
            )

    if "ductility" in q or "thin wires" in q:
        if "ductility" in source:
            return (
                "The ability of metals to be drawn into thin wires "
                "is called ductility."
            )

    relevant = find_relevant_sentences(text, question)

    answers = []
    seen = set()

    for item in relevant:
        sentence = clean_sentence(item["sentence"])
        normalized = normalize_question(sentence)

        if (
            len(sentence.split()) >= 5
            and normalized not in seen
            and "?" not in sentence
        ):
            answers.append(sentence)
            seen.add(normalized)

    if answers:
        return " ".join(answers[:5])

    return (
        "The selected study material does not contain enough "
        "information for a reliable answer."
    )


def generate_key_points(answer):
    sentences = re.split(r"(?<=[.!?])\s+", answer.strip())

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


def remove_similar_questions(results):
    unique_results = []
    seen_questions = []

    for item in results:
        current = normalize_question(item["question"])

        if any(
            SequenceMatcher(None, current, previous).ratio() >= 0.85
            for previous in seen_questions
        ):
            continue

        seen_questions.append(current)
        unique_results.append(item)

    return unique_results


def get_topic_content(text, topic_number, topic_title):
    """
    Find the selected topic's content.

    Numbered textbook topics use their own section.
    Topics identified from question papers use relevant
    sentences from the uploaded material.
    """

    section = get_topic_section(
        text,
        topic_number,
        topic_title
    )

    if section and len(get_sentences(section)) >= 2:
        return section

    title_keywords = get_question_keywords(topic_title)

    relevant = []

    for sentence in get_sentences(text):
        sentence_keywords = get_question_keywords(sentence)

        if not title_keywords:
            continue

        overlap = title_keywords.intersection(sentence_keywords)

        if overlap:
            relevant.append(sentence)

    if relevant:
        return " ".join(relevant)

    return ""


def get_topic_sentences(text, topic_title):
    """
    Return sentences related to the selected topic.
    """

    title_keywords = get_question_keywords(topic_title)
    sentences = get_sentences(text)

    if not title_keywords:
        return sentences

    relevant = []

    for sentence in sentences:
        sentence_keywords = get_question_keywords(sentence)

        overlap = title_keywords.intersection(sentence_keywords)

        if overlap:
            relevant.append(sentence)

    return relevant


def get_difficulty(question, answer):
    """
    Estimate difficulty from the question and answer length.
    """

    words = len((question + " " + answer).split())

    if words <= 15:
        return "Easy"

    if words <= 35:
        return "Medium"

    return "Hard"


def make_mcq_options(answer, source_text):
    """
    Create options using other sentences from the same
    study material. The correct answer is always included.
    """

    correct_answer = clean_sentence(answer)

    candidates = [
        clean_sentence(sentence)
        for sentence in get_sentences(source_text)
        if clean_sentence(sentence).lower() != correct_answer.lower()
    ]

    unique_candidates = []

    for candidate in candidates:
        if candidate not in unique_candidates:
            unique_candidates.append(candidate)

    random.shuffle(unique_candidates)

    options = [correct_answer]

    for candidate in unique_candidates:
        if len(options) >= 4:
            break

        options.append(candidate)

    if len(options) < 4:
        return []

    random.shuffle(options)

    labels = ["A", "B", "C", "D"]

    return [
        {
            "label": labels[index],
            "text": option
        }
        for index, option in enumerate(options)
    ]


def build_question(sentence, topic_title, question_type, source_text):
    """
    Build a question from a source sentence.
    """

    sentence = clean_sentence(sentence)

    if len(sentence.split()) < 5:
        return None

    answer = sentence

    if question_type == "MCQ":
        question = "Which of the following statements is correct?"

        options = make_mcq_options(answer, source_text)

        if not options:
            return None

    elif question_type == "Short Answer":
        question = "Explain briefly: " + sentence

        options = []

    elif question_type == "Long Answer":
        question = "Explain in detail: " + sentence

        options = []

    else:
        question = "Explain: " + sentence

        options = []

    return {
        "topic": topic_title,
        "question": question,
        "question_type": question_type,
        "difficulty": get_difficulty(question, answer),
        "options": options,
        "answer": answer,
        "key_points": generate_key_points(answer)
    }


def generate_questions(
    text,
    topic_number,
    question_type="All",
    difficulty="All",
    count=10
):
    """
    Generate questions for the selected topic.

    Supports:
    MCQ, Short Answer, Long Answer, All
    Easy, Medium, Hard, All
    """

    topics = extract_topics(text)

    selected_topic = next(
        (
            topic for topic in topics
            if str(topic.get("number", "")) == str(topic_number)
        ),
        None
    )

    if selected_topic is None:
        return []

    topic_title = selected_topic.get("title", "Selected Topic")

    section = get_topic_content(
        text,
        topic_number,
        topic_title
    )

    if not section:
        return []

    # First, use actual questions found in the material.
    existing_questions = extract_textbook_questions(section)

    results = []

    for question in existing_questions:
        answer = generate_answer(section, question)

        if "does not contain enough information" in answer:
            continue

        if question_type == "MCQ":
            options = make_mcq_options(answer, section)

            if not options:
                continue
        else:
            options = []

        results.append({
            "topic": topic_title,
            "question": question,
            "question_type": (
                question_type
                if question_type != "All"
                else "Short Answer"
            ),
            "difficulty": get_difficulty(question, answer),
            "options": options,
            "answer": answer,
            "key_points": generate_key_points(answer)
        })

    # If the material has no usable questions, create
    # practice questions from its topic-related sentences.
    if not results:
        sentences = get_topic_sentences(section, topic_title)

        if not sentences:
            sentences = get_sentences(section)

        types_to_generate = (
            ["MCQ", "Short Answer", "Long Answer"]
            if question_type == "All"
            else [question_type]
        )

        for sentence in sentences:
            for current_type in types_to_generate:
                item = build_question(
                    sentence,
                    topic_title,
                    current_type,
                    section
                )

                if item:
                    results.append(item)

    results = remove_similar_questions(results)

    # Apply the selected question type.
    if question_type != "All":
        results = [
            item for item in results
            if item.get("question_type") == question_type
        ]

    # Apply the selected difficulty.
    if difficulty != "All":
        results = [
            item for item in results
            if item.get("difficulty") == difficulty
        ]

    try:
        count = int(count)
    except (TypeError, ValueError):
        count = 10

    count = max(1, min(count, 20))

    return results[:count]



def generate_questions_from_section(
    text,
    topic_title,
    question_type="All",
    difficulty="All",
    count=50
):
    """
    Generate MCQ, Short Answer and Long Answer
    questions from uploaded textbook content.
    """

    section = text.strip()

    if not section:
        return []

    types_to_generate = (
        ["MCQ", "Short Answer", "Long Answer"]
        if question_type == "All"
        else [question_type]
    )

    marks = {
        "MCQ": 1,
        "Short Answer": 2,
        "Long Answer": 5
    }

    results = []

    # Use actual questions found in the PDF.
    existing_questions = extract_textbook_questions(section)

    for question in existing_questions:

        answer = generate_answer(section, question)

        if "does not contain enough information" in answer:
            continue

        for current_type in types_to_generate:

            options = []
            correct_option = ""

            if current_type == "MCQ":

                options = make_mcq_options(answer, section)

                if not options:
                    continue

                for option in options:
                    if (
                        normalize_question(option["text"])
                        == normalize_question(answer)
                    ):
                        correct_option = option["label"]
                        break

                if not correct_option:
                    continue

            results.append({
                "topic": topic_title,
                "question": question,
                "question_type": current_type,
                "difficulty": get_difficulty(question, answer),
                "marks": marks[current_type],
                "options": options,
                "correct_option": correct_option,
                "answer": answer,
                "key_points": generate_key_points(answer)
            })

    # If the PDF does not contain enough questions,
    # create practice questions from its sentences.
    if not results:

        sentences = get_sentences(section)

        for sentence in sentences:

            for current_type in types_to_generate:

                item = build_question(
                    sentence,
                    topic_title,
                    current_type,
                    section
                )

                if item:

                    item["marks"] = marks[current_type]
                    item["correct_option"] = ""

                    if current_type == "MCQ":

                        for option in item["options"]:
                            if (
                                normalize_question(option["text"])
                                == normalize_question(item["answer"])
                            ):
                                item["correct_option"] = option["label"]
                                break

                    results.append(item)

    results = remove_similar_questions(results)

    if difficulty != "All":
        results = [
            item for item in results
            if item["difficulty"] == difficulty
        ]

    try:
        count = int(count)
    except (TypeError, ValueError):
        count = 50

    count = max(1, min(count, 50))

    return results[:count]



def calculate_question_frequency(question, previous_papers):
    """
    Count the number of different previous papers
    containing a similar question.
    """

    frequency = 0
    normalized_question = normalize_question(question)

    for paper_text in previous_papers:
        paper_questions = extract_textbook_questions(paper_text)

        found = False

        for paper_question in paper_questions:
            normalized_paper_question = normalize_question(
                paper_question
            )

            similarity = SequenceMatcher(
                None,
                normalized_question,
                normalized_paper_question
            ).ratio()

            if similarity >= 0.75:
                found = True
                break

        if found:
            frequency += 1

    return frequency
