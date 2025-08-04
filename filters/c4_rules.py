import re

TERMINAL_PUNCTUATION = {'.', '!', '?', '"'}

def _preprocess_text(text):
    lowered = text.lower()
    lines = text.splitlines()
    sentences = re.split(r'[.!?]', text)
    return lowered, lines, sentences

def filter_non_terminal_punctuation_lines(text):
    """Return text with only lines ending in terminal punctuation."""
    lines = text.splitlines()
    return "\n".join(
        line for line in lines
        if line.strip() and line.strip()[-1] in TERMINAL_PUNCTUATION
    )

def filter_less_sentence_pages(text):
    return text.count('.') < 3

def filter_less_word_lines(text):
    for line in text.splitlines():
        if len(line.split()) < 5:
            return True
    return False


def filter_javascript_warning_lines(text):
    # Filter all lines that contain 'javascript'
    lowered_lines = text.splitlines()
    return "\n".join(
        line for line in lowered_lines
        if 'javascript' not in line.lower()
    )

def filter_lorem_ipsum_pages(text):
    return 'lorem ipsum' in text.lower()

def filter_code_snippet_pages(text):
    lowered = text.lower()
    return '{' in text or '}' in text or 'function' in lowered

def filter_duplicate_three_sentence_spans(text):
    sentences = re.split(r'[.!?]', text)
    spans = set()
    for i in range(len(sentences) - 2):
        span = " ".join(sentences[i:i+3]).strip()
        if span in spans:
            return True
        spans.add(span)
    return False
