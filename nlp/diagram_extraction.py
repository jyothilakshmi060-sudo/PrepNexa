import os
import re
import fitz


# =========================================================
# Extract diagrams from PDF
# =========================================================

def extract_pdf_images(pdf_path, output_folder):

    os.makedirs(output_folder, exist_ok=True)

    diagrams = []

    pdf = fitz.open(pdf_path)

    diagram_number = 1

    for page_number, page in enumerate(pdf, start=1):

        images = page.get_images(full=True)

        for image_info in images:

            xref = image_info[0]

            try:

                # Find where the image appears on the PDF page
                image_rects = page.get_image_rects(xref)

                if not image_rects:
                    continue

                rect = image_rects[0]

                # Render the image through the PDF page.
                # This keeps the correct page orientation.
                matrix = fitz.Matrix(2, 2)

                pix = page.get_pixmap(
                    matrix=matrix,
                    clip=rect,
                    alpha=False
                )

                filename = (
                    f"page_{page_number}_"
                    f"diagram_{diagram_number}.png"
                )

                output_path = os.path.join(
                    output_folder,
                    filename
                )

                pix.save(output_path)

                diagrams.append(
                    {
                        "page": page_number,
                        "filename": filename,
                        "path": "/data/diagrams/" + filename
                    }
                )

                diagram_number += 1

            except Exception as error:

                print(
                    f"Could not extract image "
                    f"from page {page_number}: {error}"
                )

    pdf.close()

    return diagrams


# =========================================================
# Question words that commonly indicate a diagram
# =========================================================

DIAGRAM_KEYWORDS = {
    "diagram",
    "draw",
    "label",
    "labelled",
    "labeled",
    "structure",
    "parts",
    "organ",
    "system",
    "process",
    "flow",
    "pathway",
    "working",
    "mechanism",
    "figure",
    "illustrate",
    "show",
    "explain",
    "internal",
    "external"
}


# =========================================================
# Get useful words from question
# =========================================================

def get_question_words(question):

    words = re.findall(
        r"\b[a-zA-Z]{4,}\b",
        question.lower()
    )

    stop_words = {
        "what",
        "when",
        "where",
        "which",
        "would",
        "could",
        "should",
        "does",
        "do",
        "did",
        "why",
        "how",
        "are",
        "is",
        "the",
        "this",
        "that",
        "these",
        "those",
        "from",
        "with",
        "about",
        "into",
        "used",
        "use",
        "following",
        "explain"
    }

    return {
        word
        for word in words
        if word not in stop_words
    }


# =========================================================
# Decide whether question needs a diagram
# =========================================================

def question_needs_diagram(question):

    question_lower = question.lower()

    words = get_question_words(question)

    # Direct diagram-related wording
    for keyword in DIAGRAM_KEYWORDS:

        if keyword in question_lower:
            return True

    # Structure/process questions are often diagram-friendly
    structure_words = {
        "structure",
        "organ",
        "system",
        "parts",
        "process",
        "working",
        "pathway"
    }

    if words.intersection(structure_words):

        return True

    return False


# =========================================================
# Find diagrams relevant to a question
# =========================================================

def find_relevant_diagrams(
    question,
    diagrams,
    page_texts
):

    if not question_needs_diagram(question):

        return []

    question_words = get_question_words(question)

    page_scores = []

    for page_number, page_text in page_texts.items():

        page_words = set(
            re.findall(
                r"\b[a-zA-Z]{4,}\b",
                page_text.lower()
            )
        )

        overlap = question_words.intersection(
            page_words
        )

        score = len(overlap)

        if score > 0:

            page_scores.append(
                (
                    page_number,
                    score
                )
            )

    page_scores.sort(
        key=lambda item: item[1],
        reverse=True
    )

    relevant_pages = {
        page
        for page, score in page_scores[:3]
        if score >= 1
    }

    relevant_diagrams = []

    for diagram in diagrams:

        if diagram["page"] in relevant_pages:

            relevant_diagrams.append(
                diagram
            )

    # Maximum 2 diagrams for one question
    return relevant_diagrams[:2]