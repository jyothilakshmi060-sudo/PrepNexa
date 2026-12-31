
from flask import Flask, render_template, request, send_from_directory, jsonify
import os
import json
import shutil
import re
import fitz
from werkzeug.utils import secure_filename

from database.db import get_connection, create_tables
from nlp.text_cleaning import clean_text
from nlp.topic_extraction import extract_topics
from nlp.question_paper_analysis import analyze_question_paper
from nlp.lesson_extraction import extract_lesson_section
from nlp.question_generation import (
    generate_questions,
    generate_questions_from_section,
    generate_answer,
    generate_key_points,
    get_sentences,
    calculate_question_frequency,
    extract_textbook_questions,
    remove_similar_questions
)
from nlp.practice_question_bank import (
    get_practice_topics,
    get_practice_questions
)
from nlp.mind_map_knowledge import get_mind_map_knowledge
from nlp.answer_evaluation import evaluate_answer
from nlp.diagram_extraction import (
    extract_pdf_images,
    find_relevant_diagrams
)


app = Flask(__name__)
create_tables()


# =========================================================
# FOLDERS AND FILE PATHS
# =========================================================

UPLOAD_FOLDER = "uploads"
DATA_FOLDER = "data"

DIAGRAM_FOLDER = os.path.join(DATA_FOLDER, "diagrams")
PAGE_TEXT_FILE = os.path.join(DATA_FOLDER, "page_texts.json")
DIAGRAM_INFO_FILE = os.path.join(DATA_FOLDER, "diagrams.json")

ENGINEERING_CATALOG_FILE = os.path.join(
    DATA_FOLDER,
    "engineering_catalog.json"
)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["DATA_FOLDER"] = DATA_FOLDER
app.config["DIAGRAM_FOLDER"] = DIAGRAM_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(DATA_FOLDER, exist_ok=True)
os.makedirs(DIAGRAM_FOLDER, exist_ok=True)


# =========================================================
# HOME
# =========================================================

@app.route("/")
def home():
    return render_template("index.html")


# =========================================================
# EDUCATION SELECTION
# =========================================================

@app.route("/education", methods=["GET", "POST"])
def education():

    if request.method == "POST":

        school_type = request.form.get("school_type", "")
        board = request.form.get("board", "")
        class_level = request.form.get("class_level", "")
        academic_year = request.form.get("academic_year", "")
        subject = request.form.get("subject", "")

        branch = request.form.get("branch", "")
        vtu_scheme = request.form.get("vtu_scheme", "")

        semester = class_level
        institution = board

        return render_template(
            "dashboard.html",
            school_type=school_type,
            board=board,
            class_level=class_level,
            academic_year=academic_year,
            subject=subject,
            branch=branch,
            vtu_scheme=vtu_scheme,
            semester=semester,
            institution=institution
        )

    return render_template("education.html")


# =========================================================
# ENGINEERING SUBJECTS
# =========================================================

@app.route("/get-engineering-subjects")
def get_engineering_subjects():

    institution = request.args.get("institution", "").strip()
    scheme = request.args.get("scheme", "").strip()
    branch = request.args.get("branch", "").strip()
    semester = request.args.get("semester", "").strip()

    semester = semester.replace("Semester ", "").strip()

    if not all([institution, branch, semester]):
        return jsonify({
            "success": False,
            "subjects": [],
            "message": "Please select institution, branch and semester."
        }), 400

    if not os.path.exists(ENGINEERING_CATALOG_FILE):
        return jsonify({
            "success": False,
            "subjects": [],
            "message": "Engineering syllabus catalogue is not available yet."
        })

    try:
        with open(
            ENGINEERING_CATALOG_FILE,
            "r",
            encoding="utf-8"
        ) as file:
            catalogue = json.load(file)

    except (json.JSONDecodeError, OSError):
        return jsonify({
            "success": False,
            "subjects": [],
            "message": "Unable to read the syllabus catalogue."
        }), 500

    institution_data = catalogue.get(institution, {})

    if institution in ["VTU", "Other University"]:
        vtu_data = catalogue.get("VTU", {})
        institution_data = vtu_data.get(scheme, {})

    subjects = (
        institution_data
        .get(branch, {})
        .get(semester, [])
    )

    return jsonify({
        "success": True,
        "subjects": subjects,
        "message": (
            "Subjects loaded successfully."
            if subjects
            else "No syllabus has been added for this selection yet."
        )
    })


# =========================================================
# DASHBOARD
# =========================================================

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# =========================================================
# FORMULA LIBRARY
# =========================================================

@app.route("/formula-library")
def formula_library():
    return render_template("formula_library.html")


# =========================================================
# LESSON STUDY
# =========================================================

@app.route("/lesson-study")
def lesson_study():

    text_file = os.path.join(
        app.config["DATA_FOLDER"],
        "current_material.txt"
    )

    topics = []

    if os.path.exists(text_file):

        with open(text_file, "r", encoding="utf-8") as f:
            textbook_text = f.read()

        topics = extract_topics(textbook_text)

    return render_template(
        "lesson_study.html",
        topics=topics
    )


# =========================================================
# LESSON CONTENT
# =========================================================

@app.route("/lesson-study/topic/<path:topic_number>")
def lesson_content(topic_number):

    lesson_text = ""
    topic_title = topic_number
    questions = []
    diagrams = []
    page_texts = {}

    text_file = os.path.join(
        app.config["DATA_FOLDER"],
        "current_material.txt"
    )

    if os.path.exists(text_file):

        with open(text_file, "r", encoding="utf-8") as f:
            textbook_text = f.read()

        available_topics = extract_topics(textbook_text)

        selected_number = None

        # Match either the original topic number or its title
        for item in available_topics:

            number = str(item.get("number", "")).strip()
            title = str(item.get("title", "")).strip()

            if (
                topic_number.strip().casefold() == number.casefold()
                or topic_number.strip().casefold() == title.casefold()
            ):

                selected_number = number
                topic_title = title
                break

        # Extract the matching textbook section
        if selected_number:

            lesson_text = extract_lesson_section(
                textbook_text,
                selected_number
            )

        else:

            lesson_text = (
                "This topic was not found in your uploaded textbook. "
                "Please upload the relevant textbook or select a topic "
                "that is available in your study material."
            )

        if lesson_text.strip() and selected_number:

            questions = generate_questions_from_section(
                lesson_text,
                topic_title
            )

    else:

        lesson_text = (
            "Please upload your textbook or study material first "
            "from the Study Material section."
        )

    # Load page text information
    if os.path.exists(PAGE_TEXT_FILE):

        try:

            with open(
                PAGE_TEXT_FILE,
                "r",
                encoding="utf-8"
            ) as f:

                page_texts = json.load(f)

        except (json.JSONDecodeError, OSError):

            page_texts = {}

    # Load extracted diagrams
    if os.path.exists(DIAGRAM_INFO_FILE):

        try:

            with open(
                DIAGRAM_INFO_FILE,
                "r",
                encoding="utf-8"
            ) as f:

                diagrams = json.load(f)

        except (json.JSONDecodeError, OSError):

            diagrams = []

    # Attach relevant diagrams to generated questions
    for item in questions:

        item["diagrams"] = find_relevant_diagrams(
            item.get("question", ""),
            diagrams,
            page_texts
        )

    return render_template(
        "lesson_content.html",
        lesson=topic_title,
        lesson_text=lesson_text,
        questions=questions
    )


# =========================================================
# STUDY MATERIAL UPLOAD
# =========================================================

@app.route("/study-material", methods=["GET", "POST"])
def study_material():

    if request.method == "POST":

        material_type = request.form.get(
            "material_type", "Textbook"
        ).strip()

        board = request.form.get("board", "").strip()
        class_level = request.form.get("class_level", "").strip()
        subject = request.form.get("subject", "").strip()
        academic_year = request.form.get("academic_year", "").strip()

        file = request.files.get("material_file")

        if not file or not file.filename:
            return "Please select a file to upload.", 400

        filename = secure_filename(file.filename)

        if not filename:
            return "Invalid filename.", 400

        file_path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename
        )

        connection = get_connection()

        try:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT id
                FROM official_materials
                WHERE material_type = ?
                  AND board = ?
                  AND class_level = ?
                  AND subject = ?
                  AND academic_year = ?
                  AND title = ?
                LIMIT 1
            """, (
                material_type,
                board,
                class_level,
                subject,
                academic_year,
                filename
            ))

            existing_material = cursor.fetchone()

            file.save(file_path)

            try:

                if not existing_material:

                    cursor.execute("""
                        INSERT INTO official_materials
                        (
                            material_type,
                            board,
                            class_level,
                            subject,
                            academic_year,
                            title,
                            file_path
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        material_type,
                        board,
                        class_level,
                        subject,
                        academic_year,
                        filename,
                        file_path
                    ))

                    if material_type == "Question Paper":

                        cursor.execute("""
                            INSERT INTO question_papers
                            (
                                board,
                                class_level,
                                subject,
                                academic_year,
                                exam_year,
                                title,
                                file_path
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        """, (
                            board,
                            class_level,
                            subject,
                            academic_year,
                            "",
                            filename,
                            file_path
                        ))

                connection.commit()

            except Exception:
                connection.rollback()
                raise

        finally:
            connection.close()

        text = ""
        topics = []
        page_count = 0
        page_texts = {}
        question_groups = []

        if filename.lower().endswith(".pdf"):

            pdf = fitz.open(file_path)

            try:

                page_count = len(pdf)

                for page_number, page in enumerate(pdf, start=1):

                    page_text = page.get_text("text")
                    page_texts[str(page_number)] = page_text
                    text += "\n" + page_text

            finally:
                pdf.close()

            text = clean_text(text)
            topics = extract_topics(text)

            if material_type.lower() == "question paper":
                question_groups = analyze_question_paper(
                    text,
                    subject
                )

            text_file = os.path.join(
                app.config["DATA_FOLDER"],
                "current_material.txt"
            )

            with open(text_file, "w", encoding="utf-8") as f:
                f.write(text)

            with open(
                PAGE_TEXT_FILE,
                "w",
                encoding="utf-8"
            ) as f:
                json.dump(
                    page_texts,
                    f,
                    indent=4,
                    ensure_ascii=False
                )

            if os.path.exists(app.config["DIAGRAM_FOLDER"]):
                shutil.rmtree(app.config["DIAGRAM_FOLDER"])

            os.makedirs(
                app.config["DIAGRAM_FOLDER"],
                exist_ok=True
            )

            diagrams = extract_pdf_images(
                file_path,
                app.config["DIAGRAM_FOLDER"]
            )

            with open(
                DIAGRAM_INFO_FILE,
                "w",
                encoding="utf-8"
            ) as f:
                json.dump(
                    diagrams,
                    f,
                    indent=4,
                    ensure_ascii=False
                )

        else:
            return "Please upload a PDF file.", 400

        return render_template(
            "material_result.html",
            material_type=material_type,
            subject=subject,
            file_name=filename,
            page_count=page_count,
            text=text[:5000],
            topics=topics,
            question_groups=question_groups
        )

    return render_template("study_material.html")


# =========================================================
# DIAGRAM LEARNING
# =========================================================

@app.route("/diagram-learning")
def diagram_learning():

    diagrams = []
    page_texts = {}

    selected_topic = request.args.get(
        "topic",
        ""
    ).strip()

    if os.path.exists(DIAGRAM_INFO_FILE):

        try:
            with open(
                DIAGRAM_INFO_FILE,
                "r",
                encoding="utf-8"
            ) as file:
                diagrams = json.load(file)

        except (json.JSONDecodeError, OSError):
            diagrams = []

    if os.path.exists(PAGE_TEXT_FILE):

        try:
            with open(
                PAGE_TEXT_FILE,
                "r",
                encoding="utf-8"
            ) as file:
                page_texts = json.load(file)

        except (json.JSONDecodeError, OSError):
            page_texts = {}

    # Filter diagrams when a topic is selected or entered
    if selected_topic:

        diagrams = find_relevant_diagrams(
            selected_topic,
            diagrams,
            page_texts
        )

    return render_template(
        "diagram_learning.html",
        diagrams=diagrams,
        selected_topic=selected_topic
    )


# =========================================================
# SERVE EXTRACTED DIAGRAM IMAGES
# =========================================================

@app.route("/data/diagrams/<filename>")
def serve_diagram(filename):

    return send_from_directory(
        app.config["DIAGRAM_FOLDER"],
        filename
    )


# =========================================================
# QUESTION GENERATOR
# =========================================================

@app.route("/question-generator", methods=["GET", "POST"])
def question_generator():

    questions = []
    error = None
    topics = get_practice_topics()
    selected_topic = ""
    question_type = "All"

    if request.method == "POST":

        selected_topic = request.form.get(
            "topic_number",
            ""
        ).strip()

        question_type = request.form.get(
            "question_type",
            "All"
        ).strip()

        if question_type not in [
            "All",
            "MCQ",
            "Short Answer",
            "Long Answer"
        ]:
            question_type = "All"

        selected_topic_data = next(
            (
                topic for topic in topics
                if str(topic.get("number")) == selected_topic
            ),
            None
        )

        if not selected_topic_data:

            error = "Please select a valid topic."

        else:

            pdf_file = request.files.get("question_pdf")

            if pdf_file and pdf_file.filename:

                if not pdf_file.filename.lower().endswith(".pdf"):

                    error = "Please upload a PDF file."

                else:

                    try:

                        pdf_bytes = pdf_file.read()

                        pdf_document = fitz.open(
                            stream=pdf_bytes,
                            filetype="pdf"
                        )

                        pdf_text = "\n".join(
                            page.get_text()
                            for page in pdf_document
                        )

                        pdf_document.close()

                        if not pdf_text.strip():

                            error = "No readable text found in this PDF."

                        else:

                            questions = generate_questions_from_section(
                                pdf_text,
                                selected_topic_data["title"],
                                question_type,
                                "All",
                                50
                            )

                            if not questions:
                                error = (
                                    "No questions could be generated "
                                    "from this PDF. Try another PDF."
                                )

                    except Exception as e:

                        print("PDF question generation error:", e)

                        error = (
                            "Unable to read this PDF. "
                            "Please try another file."
                        )

            else:

                questions = get_practice_questions(
                    selected_topic,
                    question_type,
                    "All",
                    50
                )

                if not questions:
                    error = "No questions are available for this topic."

    return render_template(
        "question_generator.html",
        questions=questions,
        topics=topics,
        selected_topic=selected_topic,
        question_type=question_type,
        error=error
    )


# =========================================================
# ANSWER EVALUATION
# =========================================================

@app.route("/answer-evaluation", methods=["GET", "POST"])
def answer_evaluation():

    evaluation = None

    if request.method == "POST":

        question = request.form.get(
            "question", ""
        ).strip()

        student_answer = request.form.get(
            "answer", ""
        ).strip()

        if not question or not student_answer:

            evaluation = {
                "error": "Please enter both the question and your answer."
            }

        else:

            question_lower = question.lower()

            # =========================================
            # EXAMPLE 1: BINARY SEARCH
            # =========================================

            if "binary search" in question_lower:

                expected_answer = """
Binary Search is an efficient searching algorithm used to find an element in a sorted array.

Working:
1. Find the middle element.
2. Compare it with the search key.
3. If both are equal, the element is found.
4. If the key is smaller, search the left half.
5. If the key is larger, search the right half.
6. Repeat until the element is found or the search space is empty.

Example:
Array = [10, 20, 30, 40, 50, 60, 70]
Search key = 50.

The middle element is 40. Since 50 is greater than 40, search the right half. The next middle element is 60. Since 50 is smaller than 60, search the left half. The element 50 is found.

Algorithm:
1. Set low = 0 and high = n - 1.
2. Calculate mid.
3. Compare array[mid] with the key.
4. Update low or high.
5. Repeat until found or low > high.

Binary Search reduces the search space by half in every iteration.
"""

                key_points = [
                    "Binary Search is used on a sorted array.",
                    "Find the middle element of the array.",
                    "Compare the middle element with the search key.",
                    "Search the left or right half based on comparison.",
                    "Repeat until the element is found or the search space is empty.",
                    "Binary Search has logarithmic average and worst case time complexity."
                ]

                formula = (
                    "mid = floor((low + high) / 2)\n\n"
                    "Best Case: O(1)\n"
                    "Average Case: O(log n)\n"
                    "Worst Case: O(log n)"
                )

                diagram = """
       BINARY SEARCH

 [10] [20] [30] [40] [50] [60] [70]
                   |
              Middle = 40

       Search key = 50

       50 > 40
       Search right half

                  [50] [60] [70]
                    |
                Find 50!

             ELEMENT FOUND
"""

            # =========================================
            # EXAMPLE 2: TIME COMPLEXITY
            # =========================================

            elif "time complexity" in question_lower or "big-o" in question_lower:

                expected_answer = """
Time Complexity describes how the running time of an algorithm increases as the input size increases.

Big-O Notation represents the upper bound of an algorithm's growth rate.

Common time complexities:

1. O(1) - Constant time. Example: Accessing an array element.
2. O(log n) - Logarithmic time. Example: Binary Search.
3. O(n) - Linear time. Example: Linear Search.
4. O(n log n) - Linearithmic time. Example: Merge Sort.
5. O(n²) - Quadratic time. Example: Bubble Sort.

For a loop that executes n times, the time complexity is O(n).

Big-O notation helps compare the efficiency of algorithms.
"""

                key_points = [
                    "Time Complexity describes how algorithm running time grows with input size.",
                    "Big-O notation represents an upper bound on growth rate.",
                    "O(1) represents constant time complexity.",
                    "O(log n) represents logarithmic time complexity.",
                    "O(n) represents linear time complexity.",
                    "O(n log n) represents linearithmic time complexity.",
                    "O(n squared) represents quadratic time complexity."
                ]

                formula = (
                    "T(n) = O(f(n))\n\n"
                    "O(1) - Constant\n"
                    "O(log n) - Logarithmic\n"
                    "O(n) - Linear\n"
                    "O(n log n) - Linearithmic\n"
                    "O(n²) - Quadratic"
                )

                diagram = """
       TIME COMPLEXITY

       O(1)       Constant
       O(log n)   Logarithmic
       O(n)       Linear
       O(n log n) Linearithmic
       O(n²)      Quadratic

       Increasing input size →
"""

            # =========================================
            # EXAMPLE 3: OSI MODEL
            # =========================================

            elif "osi" in question_lower:

                expected_answer = """
The OSI (Open Systems Interconnection) model is a conceptual framework that explains how data is communicated between computers over a network.

It consists of seven layers.

1. Physical Layer: Transmits raw bits through the physical medium.
2. Data Link Layer: Provides node-to-node data transfer using frames.
3. Network Layer: Handles logical addressing and routing.
4. Transport Layer: Provides end-to-end data delivery.
5. Session Layer: Establishes and manages communication sessions.
6. Presentation Layer: Handles data translation, encryption and compression.
7. Application Layer: Provides network services to user applications.

The OSI model makes network communication easier to understand and organize.
"""

                key_points = [
                    "OSI stands for Open Systems Interconnection.",
                    "It is a conceptual model for network communication.",
                    "The OSI model contains seven layers.",
                    "Physical Layer transmits raw bits.",
                    "Data Link Layer handles frames.",
                    "Network Layer handles routing.",
                    "Transport Layer provides end-to-end delivery.",
                    "Session Layer manages communication sessions.",
                    "Presentation Layer handles translation and encryption.",
                    "Application Layer provides network services."
                ]

                formula = (
                    "7 - Application Layer\n"
                    "6 - Presentation Layer\n"
                    "5 - Session Layer\n"
                    "4 - Transport Layer\n"
                    "3 - Network Layer\n"
                    "2 - Data Link Layer\n"
                    "1 - Physical Layer"
                )

                diagram = """
       OSI MODEL

  +-----------------------+
  | 7. Application Layer  |
  +-----------------------+
  | 6. Presentation Layer |
  +-----------------------+
  | 5. Session Layer      |
  +-----------------------+
  | 4. Transport Layer    |
  +-----------------------+
  | 3. Network Layer      |
  +-----------------------+
  | 2. Data Link Layer    |
  +-----------------------+
  | 1. Physical Layer     |
  +-----------------------+
"""

            # =========================================
            # NORMAL TEXTBOOK QUESTION
            # =========================================

            else:

                text_file = os.path.join(
                    app.config["DATA_FOLDER"],
                    "current_material.txt"
                )

                if not os.path.exists(text_file):

                    evaluation = {
                        "error": (
                            "Please upload your textbook or study material first."
                        )
                    }

                else:

                    with open(
                        text_file,
                        "r",
                        encoding="utf-8"
                    ) as f:

                        textbook_text = f.read()

                    expected_answer = generate_answer(
                        textbook_text,
                        question
                    )

                    key_points = generate_key_points(
                        expected_answer
                    )

                    formula = ""
                    diagram = ""

            # =========================================
            # EVALUATE ANSWER
            # =========================================

            if evaluation is None:

                evaluation = evaluate_answer(
                    student_answer,
                    expected_answer,
                    key_points
                )

                evaluation["question"] = question
                evaluation["formula"] = formula
                evaluation["diagram"] = diagram

    return render_template(
        "answer_evaluation.html",
        evaluation=evaluation
    )


# =========================================================
# SIMILAR QUESTIONS PAGE
# =========================================================

@app.route("/similar-questions")
def similar_questions():
    return render_template("similar_questions.html")


# =========================================================
# GET SIMILAR QUESTION TOPICS
# =========================================================

@app.route("/api/similar-question-topics")
def get_similar_question_topics():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT subject, title
            FROM question_papers
        """)

        papers = cursor.fetchall()

    finally:
        connection.close()

    topics = set()

    for paper in papers:

        if paper["subject"]:
            topics.add(paper["subject"].strip())

        if paper["title"]:
            topics.add(paper["title"].strip())

    return jsonify({
        "success": True,
        "topics": sorted(topics)
    })


# =========================================================
# FIND SIMILAR QUESTIONS
# =========================================================

@app.route("/api/similar-questions", methods=["POST"])
def get_similar_questions():

    data = request.get_json(silent=True) or {}

    topic = data.get("topic", "").strip()

    if not topic:

        return jsonify({
            "success": False,
            "message": "Please enter a topic."
        }), 400

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT board, class_level, subject,
                   academic_year, title, file_path
            FROM question_papers
        """)

        papers = cursor.fetchall()

    finally:
        connection.close()

    previous_papers = []

    for paper in papers:

        file_path = paper["file_path"]

        if not file_path or not os.path.exists(file_path):
            continue

        if not file_path.lower().endswith(".pdf"):
            continue

        pdf = fitz.open(file_path)

        try:

            paper_text = "\n".join(
                page.get_text("text")
                for page in pdf
            )

        finally:
            pdf.close()

        if paper_text.strip():

            previous_papers.append({
                "text": paper_text,
                "title": paper["title"],
                "board": paper["board"],
                "class_level": paper["class_level"],
                "subject": paper["subject"],
                "academic_year": paper["academic_year"]
            })

    if not previous_papers:

        return jsonify({
            "success": True,
            "topic": topic,
            "questions": [],
            "message": (
                "No readable previous question papers are available yet."
            )
        })

    topic_keywords = {

        "Life Processes": [
            "life processes", "nutrition", "respiration",
            "transportation", "excretion", "photosynthesis",
            "digestion", "circulation", "nephron"
        ],

        "Control and Coordination": [
            "control", "coordination", "nervous system",
            "neuron", "brain", "hormone", "reflex action"
        ],

        "Electricity": [
            "electricity", "electric current", "resistance",
            "voltage", "ohm", "potential difference",
            "circuit", "power"
        ],

        "Light - Reflection and Refraction": [
            "light", "reflection", "refraction",
            "mirror", "lens", "focal length",
            "magnification"
        ],

        "Chemical Reactions and Equations": [
            "chemical reaction", "chemical equation",
            "oxidation", "reduction", "displacement",
            "decomposition", "combination"
        ],

        "Acids, Bases and Salts": [
            "acid", "base", "salt", "ph",
            "neutralisation", "indicator"
        ],

        "Metals and Non-metals": [
            "metal", "non-metal", "corrosion",
            "reactivity", "alloy", "ionic compound"
        ],

        "Real Numbers": [
            "real numbers", "euclid", "hcf", "lcm",
            "prime factorisation", "irrational"
        ],

        "Polynomials": [
            "polynomial", "zeroes", "zeros",
            "degree", "coefficient", "quadratic"
        ],

        "Triangles": [
            "triangle", "similarity", "congruence",
            "pythagoras", "proportionality"
        ],

        "Data Structures": [
            "data structure", "stack", "queue",
            "linked list", "tree", "array"
        ],

        "Computer Networks": [
            "computer network", "network", "protocol",
            "tcp", "ip", "routing", "topology"
        ],

        "Operating Systems": [
            "operating system", "process", "thread",
            "memory management", "scheduling",
            "deadlock", "file system"
        ]
    }

    selected_keywords = topic_keywords.get(
        topic,
        [topic.lower()]
    )

    question_results = []

    for paper in previous_papers:

        extracted_questions = extract_textbook_questions(
            paper["text"]
        )

        for question in extracted_questions:

            question_text = question.lower()

            matched_keywords = [
                keyword
                for keyword in selected_keywords
                if keyword.lower() in question_text
            ]

            if not matched_keywords:
                continue

            marks_match = re.search(
                r'(\d+)\s*(?:marks?|m)\b',
                question,
                re.IGNORECASE
            )

            question_marks = (
                int(marks_match.group(1))
                if marks_match
                else "Not specified"
            )

            question_results.append({
                "question": question,
                "topic": topic,
                "marks": question_marks,
                "source": paper["title"],
                "board": paper["board"],
                "class_level": paper["class_level"],
                "subject": paper["subject"],
                "academic_year": paper["academic_year"]
            })

    unique_results = remove_similar_questions(
        question_results
    )

    for item in unique_results:

        item["frequency"] = calculate_question_frequency(
            item["question"],
            [paper["text"] for paper in previous_papers]
        )

        source_text = ""

        for paper in previous_papers:

            if paper["title"] == item["source"]:
                source_text = paper["text"]
                break

        item["answer"] = generate_answer(
            source_text,
            item["question"]
        )

        item["key_points"] = generate_key_points(
            item["answer"]
        )

    unique_results.sort(
        key=lambda item: item["frequency"],
        reverse=True
    )

    unique_results = unique_results[:15]

    return jsonify({
        "success": True,
        "topic": topic,
        "total_papers": len(previous_papers),
        "questions": unique_results,
        "message": (
            "Question analysis completed."
            if unique_results
            else "No matching questions were found for this topic."
        )
    })


# =========================================================
# MIND MAP PAGE
# =========================================================

@app.route("/mind-map")
def mind_map():
    return render_template("mind_map.html")


# =========================================================
# GENERATE MIND MAP
# =========================================================

@app.route("/generate-mind-map", methods=["POST"])
def generate_mind_map():

    data = request.get_json(silent=True) or {}

    topic_name = data.get("topic", "").strip()

    if not topic_name:

        return jsonify({
            "error": "Please enter a topic."
        }), 400

    # Check built-in topic knowledge first
    knowledge = get_mind_map_knowledge(topic_name)

    if knowledge:

        mind_map = {}

        branch_names = {
            "definition": "definition",
            "concepts": "concepts",
            "process": "process",
            "important_points": "important_points",
            "applications": "applications"
        }

        for branch, knowledge_key in branch_names.items():

            answer = knowledge[knowledge_key]

            mind_map[branch] = {
                "answer": answer,
                "key_points": generate_key_points(answer)
            }

        return jsonify({
            "topic": topic_name.title(),
            "mind_map": mind_map
        })

    text_file = os.path.join(
        app.config["DATA_FOLDER"],
        "current_material.txt"
    )

    if not os.path.exists(text_file):

        return jsonify({
            "error": "Please upload your textbook first."
        }), 400

    with open(
        text_file,
        "r",
        encoding="utf-8"
    ) as f:
        textbook_text = f.read()

    if not textbook_text.strip():

        return jsonify({
            "error": "No readable textbook content found."
        }), 400

    # Find the selected topic
    lesson_text = ""
    matched_title = topic_name

    available_topics = extract_topics(textbook_text)

    best_match = None
    topic_words = set(topic_name.lower().split())

    for item in available_topics:

        title = item.get("title", "").strip()

        if not title:
            continue

        title_words = set(title.lower().split())

        if (
            topic_name.lower() == title.lower()
            or topic_name.lower() in title.lower()
            or title.lower() in topic_name.lower()
            or len(topic_words & title_words) >= 2
        ):

            best_match = item
            break

    if best_match:

        matched_title = best_match.get(
            "title",
            topic_name
        )

        lesson_text = extract_lesson_section(
            textbook_text,
            best_match.get("number", "")
        )

    if not lesson_text or not lesson_text.strip():
        lesson_text = textbook_text

    # Branch-specific keywords
    branch_keywords = {

        "definition": [
            "definition", "defined", "meaning",
            "called", "refers to", "known as",
            "is the process", "is the ability"
        ],

        "concepts": [
            "types", "components", "elements",
            "characteristics", "features",
            "includes", "consists of", "classification"
        ],

        "process": [
            "process", "steps", "during",
            "occurs", "takes place", "mechanism",
            "begins", "followed by"
        ],

        "important_points": [
            "important", "main", "functions",
            "role", "properties", "necessary",
            "essential", "required"
        ],

        "applications": [
            "application", "applications",
            "example", "examples", "used in",
            "useful", "helps in", "such as"
        ]
    }

    sentences = get_sentences(lesson_text)

    mind_map = {}
    used_sentences = set()

    for branch, keywords in branch_keywords.items():

        scored_sentences = []

        for sentence in sentences:

            lower_sentence = sentence.lower()

            if "?" in sentence:
                continue

            score = sum(
                1 for keyword in keywords
                if keyword in lower_sentence
            )

            if matched_title.lower() in lower_sentence:
                score += 2

            if score > 0 and sentence not in used_sentences:
                scored_sentences.append(
                    (score, sentence)
                )

        scored_sentences.sort(
            key=lambda item: item[0],
            reverse=True
        )

        selected = [
            sentence
            for score, sentence in scored_sentences[:5]
        ]

        if selected:

            answer = " ".join(selected)
            used_sentences.update(selected)

        else:

            questions = {
                "definition": f"What is {matched_title}?",
                "concepts": (
                    f"What are the main concepts of {matched_title}?"
                ),
                "process": f"How does {matched_title} work?",
                "important_points": (
                    f"What are the important points about {matched_title}?"
                ),
                "applications": (
                    f"What are the examples and applications of {matched_title}?"
                )
            }

            answer = generate_answer(
                lesson_text,
                questions[branch]
            )

        mind_map[branch] = {
            "answer": answer,
            "key_points": generate_key_points(answer)
        }

    return jsonify({
        "topic": matched_title,
        "mind_map": mind_map
    })




# =========================================================
# PREPNEXA - OFFICIAL VTU CONNECT
# =========================================================

@app.route("/vtu-connect")
def vtu_connect():

    vtu_resources = [

        {
            "title": "Official VTU Website",
            "description": "Official university announcements, notifications and updates.",
            "url": "https://vtu.ac.in/"
        },

        {
            "title": "VTU Internship Portal",
            "description": "Register and explore internship opportunities through the official VTU internship portal.",
            "url": "https://vtu.internyet.in/"
        },

        {
            "title": "VTU College Codes",
            "description": "Find affiliated engineering colleges and their official VTU college codes.",
            "url": "https://vtu.ac.in/en/affiliated-institute/"
        },

        {
            "title": "VTU e-Shikshana Channel",
            "description": "Watch educational video lectures published through VTU's e-Learning Centre.",
            "url": "https://www.youtube.com/c/VTUeShikshanaProgramme"
        },

        {
            "title": "Academic Calendar",
            "description": "Check semester schedules and academic notifications.",
            "url": "https://vtu.ac.in/academic-calendar/"
        },

        {
            "title": "Engineering Scheme and Syllabus",
            "description": "Access official engineering schemes and subject syllabi.",
            "url": "https://vtu.ac.in/en/b-e-scheme-syllabus/"
        },

        {
            "title": "VTU Placement Cell",
            "description": "Explore placement activities, career guidance, recruitment and internship information.",
            "url": "https://vtu.ac.in/vtu-placement/"
        }

    ]

    return render_template(
        "vtu_connect.html",
        resources=vtu_resources
    )



# =========================================================
# PREPNEXA - LEARN WITH VIDEOS
# =========================================================

@app.route("/learn-videos", methods=["GET", "POST"])
def learn_videos():
    topic = ""

    if request.method == "POST":
        topic = request.form.get("topic", "").strip()

    video_search_url = ""

    if topic:
        from urllib.parse import quote_plus
        video_search_url = (
            "https://www.youtube.com/results?search_query="
            + quote_plus(topic + " tutorial for students")
        )

    return render_template(
        "learn_videos.html",
        topic=topic,
        video_search_url=video_search_url
    )


# =========================================================
# PREPNEXA - CERTIFICATION
# =========================================================

@app.route("/certification", methods=["GET", "POST"])
def certification():

    quiz_questions = [
        {
            "question": "What does CPU stand for?",
            "options": [
                "Central Processing Unit",
                "Computer Personal Unit",
                "Central Program Utility",
                "Control Processing User"
            ],
            "answer": "Central Processing Unit"
        },
        {
            "question": "Which language is commonly used for web page structure?",
            "options": ["Python", "HTML", "C", "Java"],
            "answer": "HTML"
        },
        {
            "question": "Which data structure follows LIFO?",
            "options": ["Queue", "Array", "Stack", "Tree"],
            "answer": "Stack"
        },
        {
            "question": "What does RAM stand for?",
            "options": [
                "Read Access Memory",
                "Random Access Memory",
                "Run Active Memory",
                "Rapid Application Machine"
            ],
            "answer": "Random Access Memory"
        },
        {
            "question": "Which of these is a Python data type?",
            "options": ["integer", "browser", "monitor", "keyboard"],
            "answer": "integer"
        }
    ]

    result = None
    student_name = ""

    if request.method == "POST":
        student_name = request.form.get("student_name", "").strip()

        if not student_name:
            result = {
                "error": "Please enter your name before submitting."
            }
        else:
            score = 0

            for index, question in enumerate(quiz_questions):
                selected = request.form.get(f"q{index}", "")
                if selected == question["answer"]:
                    score += 1

            percentage = round(
                (score / len(quiz_questions)) * 100
            )

            passed = percentage >= 60

            result = {
                "name": student_name,
                "score": score,
                "total": len(quiz_questions),
                "percentage": percentage,
                "passed": passed
            }

    return render_template(
        "certification.html",
        questions=quiz_questions,
        result=result,
        student_name=student_name
    )


# =========================================================
# PREPNEXA - VTU SGPA AND CGPA CALCULATOR
# =========================================================

@app.route("/vtu-calculator", methods=["GET", "POST"])
def vtu_calculator():

    sgpa_result = None
    cgpa_result = None
    error = None

    if request.method == "POST":

        calculation_type = request.form.get(
            "calculation_type", "sgpa"
        )

        try:

            if calculation_type == "sgpa":

                credits = request.form.getlist("credit[]")
                grades = request.form.getlist("grade[]")

                total_credits = 0
                total_points = 0

                if not credits or len(credits) != len(grades):
                    raise ValueError("Please enter subject details.")

                for credit, grade in zip(credits, grades):

                    credit = float(credit)
                    grade = float(grade)

                    if credit <= 0 or grade < 0 or grade > 10:
                        raise ValueError(
                            "Credits must be positive and grade points must be between 0 and 10."
                        )

                    total_credits += credit
                    total_points += credit * grade

                if total_credits == 0:
                    raise ValueError("Total credits cannot be zero.")

                sgpa_result = round(
                    total_points / total_credits, 2
                )

            elif calculation_type == "cgpa":

                sgpas = request.form.getlist("sgpa[]")
                semester_credits = request.form.getlist(
                    "semester_credit[]"
                )

                total_credits = 0
                total_points = 0

                if not sgpas or len(sgpas) != len(semester_credits):
                    raise ValueError("Please enter semester details.")

                for sgpa, credit in zip(sgpas, semester_credits):

                    sgpa = float(sgpa)
                    credit = float(credit)

                    if sgpa < 0 or sgpa > 10 or credit <= 0:
                        raise ValueError(
                            "SGPA must be between 0 and 10 and credits must be positive."
                        )

                    total_credits += credit
                    total_points += sgpa * credit

                if total_credits == 0:
                    raise ValueError("Total credits cannot be zero.")

                cgpa_result = round(
                    total_points / total_credits, 2
                )

            else:
                raise ValueError("Invalid calculation type.")

        except (ValueError, TypeError):
            error = (
                "Please enter valid numbers. "
                "Check your credits and grade points."
            )

    return render_template(
        "vtu_calculator.html",
        sgpa_result=sgpa_result,
        cgpa_result=cgpa_result,
        error=error
    )



# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
