import re


def clean_text(text):

    # Normalize line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")


    # Fix common broken Life Processes heading
    text = re.sub(
        r'(?:6\.1\s+WHA\s*)+(?:T\s+ARE\s+LIFE\s+PROCESSES\?\s*)+',
        '\n\n6.1 WHAT ARE LIFE PROCESSES?\n\n',
        text,
        flags=re.IGNORECASE
    )


    # Fix another possible broken version
    text = re.sub(
        r'(?:WHA\s*)+(?:T\s+ARE\s+LIFE\s+PROCESSES\?\s*)+',
        '\n\n6.1 WHAT ARE LIFE PROCESSES?\n\n',
        text,
        flags=re.IGNORECASE
    )


    # Fix broken chapter heading
    text = re.sub(
        r'Life\s+Processes\s+6\s+CHAPTER',
        '\n\nCHAPTER 6\nLife Processes\n\n',
        text,
        flags=re.IGNORECASE
    )


    # Remove isolated page numbers
    text = re.sub(
        r'(?m)^\s*\d{1,3}\s*$',
        '',
        text
    )


    # Remove obvious broken year fragments
    text = re.sub(
        r'\b20\d{2}-\s*',
        '',
        text
    )


    # Remove repeated WHA fragments left by extraction
    text = re.sub(
        r'(?:\.\s*WHA\s*){2,}',
        ' ',
        text,
        flags=re.IGNORECASE
    )


    # Fix common words broken by PDF extraction

    text = re.sub(
        r'\bRESPIR\s+ATION\b',
        'RESPIRATION',
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r'\bTRANSPORT\s+ATION\b',
        'TRANSPORTATION',
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r'\bEX\s+CRETION\b',
        'EXCRETION',
        text,
        flags=re.IGNORECASE
    )


    # Replace multiple spaces/tabs
    text = re.sub(r'[ \t]+', ' ', text)


    # Clean spaces around new lines
    text = re.sub(r' *\n *', '\n', text)


    # Remove excessive blank lines
    text = re.sub(r'\n{3,}', '\n\n', text)


    return text.strip()