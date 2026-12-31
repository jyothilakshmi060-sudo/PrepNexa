
import re


# ==========================================
# 1. SUBJECT-WISE TOPIC GROUPS
# ==========================================

TOPIC_GROUPS = {

    "mathematics": {
        "Algebra": [
            "hcf", "lcm", "euclid", "polynomial", "zeroes",
            "degree of", "linear equation", "pair of equations",
            "quadratic", "factorisation", "factorization",
            "integer", "arithmetic progression", "common difference",
            "ap", "first 20 terms"
        ],

        "Geometry": [
            "triangle", "triangles", "tangent", "circle",
            "circles", "radius", "similar", "point of contact",
            "areas of two similar"
        ],

        "Coordinate Geometry": [
            "coordinates", "origin", "midpoint", "distance formula",
            "vertices", "perimeter"
        ],

        "Trigonometry": [
            "sin ", "cos ", "tan ", "trigonometric",
            "angle of elevation", "angle of depression"
        ],

        "Mensuration": [
            "sector", "circular garden", "circumference",
            "area of a circle", "area of the circle",
            "cylinder", "hemisphere", "volume",
            "surface area", "fencing"
        ],

        "Statistics and Probability": [
            "mean", "median", "mode", "probability",
            "fair coin", "die is thrown", "random",
            "frequency distribution", "red ball", "blue ball"
        ]
    },

    "science": {
        "Life Processes": [
            "photosynthesis", "respiration", "digestion",
            "digestive system", "bile", "transportation of water",
            "plants", "human kidney", "nephron", "human heart",
            "blood", "diaphragm"
        ],

        "Control and Coordination": [
            "reflex action", "neuron", "nervous system",
            "coordination", "brain"
        ],

        "Chemical Reactions and Acids": [
            "acid", "acids", "ph", "neutral solution",
            "litmus", "chemical reaction", "gas",
            "metal reacts", "oxygen"
        ],

        "Metals and Non-metals": [
            "metal", "metals", "non-metal", "non-metals",
            "reactivity series", "ores", "extraction"
        ],

        "Light": [
            "reflection", "human eye", "retina",
            "image is formed", "light"
        ],

        "Electricity and Magnetism": [
            "electric current", "resistance", "potential difference",
            "voltage", "resistor", "battery", "power consumed",
            "magnetic field", "conductor", "right-hand thumb"
        ],

        "Heredity": [
            "heredity", "mendel", "monohybrid",
            "unit of heredity", "gene"
        ],

        "Our Environment": [
            "ecosystem", "decomposer", "food chain",
            "trophic", "biodegradable", "non-biodegradable",
            "waste"
        ]
    },

    "engineering": {
        "Programming and Algorithms": [
            "algorithm", "problem solving", "pseudocode",
            "compiler", "interpreter", "binary search",
            "largest of three", "time complexity", "big-o"
        ],

        "Data Structures": [
            "array", "arrays", "linked list", "stack",
            "queue", "memory allocation", "access time"
        ],

        "Database Management Systems": [
            "database", "dbms", "primary key", "normalization",
            "acid properties", "sql", "relational",
            "er model", "student table", "transaction"
        ],

        "Computer Networks": [
            "ip address", "subnet mask", "osi",
            "network", "layers", "protocol"
        ],

        "Operating Systems": [
            "operating system", "process", "thread",
            "deadlock", "memory management"
        ],

        "Software Engineering": [
            "software testing", "unit testing",
            "software development life cycle", "sdlc",
            "version control", "team development"
        ],

        "Artificial Intelligence and Machine Learning": [
            "supervised", "unsupervised", "machine learning",
            "artificial intelligence"
        ],

        "Computer Fundamentals": [
            "computer system", "architecture", "cpu",
            "input/output", "memory unit", "input unit",
            "output unit"
        ]
    }
}


# ==========================================
# 2. IDENTIFY SUBJECT
# ==========================================

def identify_subject(text, subject=""):

    value = (subject + " " + text[:1500]).lower()

    if "mathemat" in value:
        return "mathematics"

    if "engineering" in value or "computer science" in value:
        return "engineering"

    if "science" in value:
        return "science"

    return "mathematics"


# ==========================================
# 3. GET MARKS FROM SECTION HEADING
# ==========================================

def get_section_marks(line):

    match = re.search(
        r"\(\s*\d+\s*[x×]\s*(\d+)\s*=\s*\d+\s*marks?\s*\)",
        line,
        re.IGNORECASE
    )

    if match:
        return int(match.group(1))

    lower = line.lower()

    if "one-mark" in lower or "one mark" in lower:
        return 1

    if "two-mark" in lower or "two mark" in lower:
        return 2

    if "three-mark" in lower or "three mark" in lower:
        return 3

    if "four-mark" in lower or "four mark" in lower:
        return 4

    if "five-mark" in lower or "five mark" in lower:
        return 5

    if "long answer" in lower:
        return 10

    return None


# ==========================================
# 4. EXTRACT QUESTIONS FROM PAPER
# ==========================================

def extract_question_items(text):

    lines = text.splitlines()

    questions = []
    current_question = None
    current_marks = None
    inside_questions = False

    for line in lines:

        line = line.strip()

        if not line:
            continue

        if re.match(
            r"^(SECTION|PART)\s+[A-E]",
            line,
            re.IGNORECASE
        ):

            if current_question:
                questions.append(current_question)
                current_question = None

            inside_questions = True

            section_marks = get_section_marks(line)

            if section_marks:
                current_marks = section_marks

            continue

        if not inside_questions:
            continue

        if re.match(
            r"^(PrepNexa|Page \d+|End of Question Paper)",
            line,
            re.IGNORECASE
        ):
            continue

        match = re.match(r"^(\d{1,2})\.\s+(.+)$", line)

        if match:

            if current_question:
                questions.append(current_question)

            current_question = {
                "number": match.group(1),
                "text": match.group(2),
                "marks": current_marks or 1
            }

        elif current_question:

            current_question["text"] += " " + line

    if current_question:
        questions.append(current_question)

    return questions


# ==========================================
# 5. EXTRACT ENGINEERING SUBQUESTIONS
# ==========================================

def split_subquestions(question):

    text = question["text"]

    parts = re.findall(
        r"\(([a-z])\)\s*(.*?)(?=\s*\([a-z]\)\s*|$)",
        text,
        re.IGNORECASE | re.DOTALL
    )

    if len(parts) < 2:
        return [question]

    result = []

    for letter, part_text in parts:

        mark_match = re.search(r"\((\d+)\)\s*$", part_text)

        if not mark_match:
            return [question]

        marks = int(mark_match.group(1))

        clean_text = re.sub(
            r"\(\d+\)\s*$",
            "",
            part_text
        ).strip()

        result.append({
            "number": question["number"] + "(" + letter.lower() + ")",
            "text": clean_text,
            "marks": marks
        })

    return result


# ==========================================
# 6. IDENTIFY TOPIC GROUP
# ==========================================

def identify_topic(question_text, subject):

    lower_text = question_text.lower()

    groups = TOPIC_GROUPS.get(subject, {})

    for group_name, keywords in groups.items():

        for keyword in keywords:

            if keyword in lower_text:
                return group_name

    return "Other Topics"


# ==========================================
# 7. MAIN QUESTION PAPER ANALYSIS
# ==========================================

def analyze_question_paper(text, subject=""):

    detected_subject = identify_subject(text, subject)

    questions = extract_question_items(text)

    grouped_topics = {}

    for question in questions:

        question_parts = split_subquestions(question)

        for item in question_parts:

            group = identify_topic(
                item["text"],
                detected_subject
            )

            if group not in grouped_topics:

                grouped_topics[group] = {
                    "title": group,
                    "questions": [],
                    "total_questions": 0,
                    "total_marks": 0
                }

            grouped_topics[group]["questions"].append({
                "number": item["number"],
                "question": item["text"],
                "marks": item["marks"]
            })

            grouped_topics[group]["total_questions"] += 1
            grouped_topics[group]["total_marks"] += item["marks"]

    return list(grouped_topics.values())
