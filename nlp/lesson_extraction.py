
import re


def extract_lesson_section(text, section_number):
    """
    Extract a numbered textbook section, including its subsections.

    Example:
    3.1   -> extracts until 3.2
    3.1.1 -> extracts until 3.1.2
    """

    section_number = str(section_number).strip()

    heading_pattern = re.compile(
        r"(?m)^[ \t]*"
        r"(?P<number>\d+(?:\.\d+)+)"
        r"[.)]?[ \t]+"
        r"(?P<title>\S.*?)"
        r"[ \t]*$"
    )

    headings = list(heading_pattern.finditer(text))

    selected_heading = None

    for heading in headings:
        if heading.group("number") == section_number:
            selected_heading = heading
            break

    if selected_heading is None:
        return ""

    start = selected_heading.start()
    selected_level = section_number.count(".")
    end = len(text)

    for heading in headings:
        if heading.start() <= selected_heading.start():
            continue

        next_level = heading.group("number").count(".")

        if next_level <= selected_level:
            end = heading.start()
            break

    return text[start:end].strip()
