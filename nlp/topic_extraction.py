
import re


def clean_topic_title(title):
    title = re.sub(r"\s+", " ", title).strip()
    return title.strip(" .-")


def extract_topics(text):
    topics = []
    seen = set()

    # ---------------------------------
    # 1. TEXTBOOK CHAPTER HEADING DETECTION
    # ---------------------------------

    pattern = re.compile(
        r"(?m)^\s*(\d+(?:\.\d+)+)\s+(.+?)\s*$"
    )

    heading_fixes = {
        ("3.2", "CHEMICAL PROPERTIES OF MET"):
            "Chemical Properties of Metals",

        ("3.2.4", "How do Metals react with Solutions of other Metal"):
            "How do Metals react with Solutions of other Metal Salts?",

        ("3.3", "HOW DO METALS AND NON-MET"):
            "How Do Metals and Non-metals React?",

        ("3.4.5", "Extracting Metals towards the Top of the"):
            "Extracting Metals towards the Top of the Activity Series",

        ("3.4", "OCCURRENCE OF MET"):
            "Occurrence of Metals",
    }

    incomplete_titles = {
        "PHYSIC",
        "CHEMIC",
        "HOW DO MET",
        "OCCURRENCE OF MET",
    }

    for match in pattern.finditer(text):
        number = match.group(1)
        title = clean_topic_title(match.group(2))

        title = heading_fixes.get((number, title), title)

        if title.isupper():
            title = title.title()

        if title.upper() in incomplete_titles or len(title) < 5:
            continue

        key = (number, title.lower())

        if key not in seen:
            topics.append({
                "number": number,
                "title": title
            })
            seen.add(key)

    # ---------------------------------
    # 2. QUESTION PAPER DETECTION
    # ---------------------------------

    is_question_paper = bool(re.search(
        r"sample question paper|question paper|maximum marks|"
        r"section\s+[A-E]\s*[-–:]",
        text,
        re.IGNORECASE
    ))

    if is_question_paper:

        question_topics = [
            (
                "Real Numbers",
                [
                    r"\bHCF\b",
                    r"\bLCM\b",
                    r"Euclid",
                    r"prime factor"
                ]
            ),
            (
                "Polynomials",
                [
                    r"\bpolynomial",
                    r"zeroes? of",
                    r"degree of the polynomial",
                    r"relationship between zeroes"
                ]
            ),
            (
                "Pair of Linear Equations",
                [
                    r"linear equations",
                    r"pair of equations",
                    r"elimination method",
                    r"substitution method"
                ]
            ),
            (
                "Quadratic Equations",
                [
                    r"quadratic equation",
                    r"factorisation",
                    r"consecutive positive integers"
                ]
            ),
            (
                "Arithmetic Progressions",
                [
                    r"\bAP\b",
                    r"common difference",
                    r"\d+(?:st|nd|rd|th) term",
                    r"sum of the first"
                ]
            ),
            (
                "Coordinate Geometry",
                [
                    r"coordinates",
                    r"origin",
                    r"midpoint",
                    r"distance formula",
                    r"vertices"
                ]
            ),
            (
                "Triangles",
                [
                    r"similar triangles",
                    r"ratio of the areas",
                    r"corresponding sides"
                ]
            ),
            (
                "Trigonometry",
                [
                    r"\bsin\b",
                    r"\bcos\b",
                    r"\btan\b",
                    r"angle of elevation",
                    r"angle of depression"
                ]
            ),
            (
                "Circles",
                [
                    r"\btangent",
                    r"point of contact",
                    r"radius through"
                ]
            ),
            (
                "Areas Related to Circles",
                [
                    r"area of a sector",
                    r"circular garden",
                    r"circumference",
                    r"area of a circle"
                ]
            ),
            (
                "Surface Areas and Volumes",
                [
                    r"\bcylinder\b",
                    r"\bhemisphere\b",
                    r"\bsolid\b",
                    r"total volume"
                ]
            ),
            (
                "Statistics",
                [
                    r"\bmean\b",
                    r"\bmedian\b",
                    r"\bmode\b",
                    r"frequency distribution"
                ]
            ),
            (
                "Probability",
                [
                    r"\bprobability\b",
                    r"\brandom\b",
                    r"\bfair coin\b",
                    r"\bdie is thrown\b"
                ]
            )
        ]
        # ---------------------------------
        # ENGINEERING QUESTION PAPER TOPICS
        # ---------------------------------

        engineering_topics = [
            (
                "Algorithms and Problem Solving",
                [r"\balgorithm\b", r"problem solving",
                 r"pseudocode", r"binary search"]
            ),
            (
                "Programming Languages",
                [r"\bcompiler\b", r"\binterpreter\b",
                 r"programming language"]
            ),
            (
                "Data Structures",
                [r"\barray\b", r"\blinked list\b",
                 r"\bstack\b", r"\bqueue\b"]
            ),
            (
                "Database Management Systems",
                [r"\bDBMS\b", r"\bprimary key\b",
                 r"\bnormalization\b", r"\bACID\b",
                 r"\bSQL\b", r"\bER model\b"]
            ),
            (
                "Operating Systems",
                [r"\boperating system\b", r"\bprocess\b",
                 r"\bthread\b", r"\bdeadlock\b"]
            ),
            (
                "Computer Networks",
                [r"\bIP address\b", r"\bsubnet mask\b",
                 r"\bOSI\b", r"\bnetwork\b"]
            ),
            (
                "Artificial Intelligence and Machine Learning",
                [r"\bsupervised learning\b",
                 r"\bunsupervised learning\b",
                 r"\bmachine learning\b",
                 r"\bartificial intelligence\b"]
            ),
            (
                "Software Engineering",
                [r"\bsoftware testing\b",
                 r"\bunit testing\b",
                 r"\bsoftware development life cycle\b",
                 r"\bversion control\b",
                 r"\bSDLC\b"]
            ),
            (
                "Computer Architecture",
                [r"\bcomputer system\b",
                 r"\bCPU\b", r"\bmemory\b",
                 r"\binput/output\b"]
            ),
            (
                "Algorithm Analysis",
                [r"\btime complexity\b",
                 r"\bBig-O\b", r"\bcomplexity\b"]
            )
        ]

        question_topics.extend(engineering_topics)
        for index, (topic_title, keywords) in enumerate(
            question_topics, start=1
        ):

            matched = any(
                re.search(keyword, text, re.IGNORECASE)
                for keyword in keywords
            )

            if matched:

                key = topic_title.lower()

                if not any(
                    item["title"].lower() == key
                    for item in topics
                ):
                    topics.append({
                        "number": f"Q{index}",
                        "title": topic_title
                    })

    # ---------------------------------
    # 3. REMOVE DUPLICATES
    # ---------------------------------

    unique_topics = []
    final_seen = set()

    for item in topics:
        key = item["title"].lower()

        if key not in final_seen:
            unique_topics.append(item)
            final_seen.add(key)

    return unique_topics
