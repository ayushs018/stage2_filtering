import numpy as np
import re


def filter_average_word_length(text, max_length):
    words = text.split()
    filtered_words = [w for w in words if len(w) <= max_length]
    return ' '.join(filtered_words)

def _char_stats(text):
    symbol_set = set("!@#$%^&*()_+=")
    punctuation_set = set(".,:;!?()[]")
    alpha_count = symbol_count = punct_count = 0

    for c in text:
        if c.isalpha():
            alpha_count += 1
        elif c in symbol_set:
            symbol_count += 1
        elif c in punctuation_set:
            punct_count += 1

    total_len = max(len(text), 1)
    return alpha_count, symbol_count, punct_count, total_len

def filter_symbol_proportion(text):
    _, symbol_count, _, total_len = _char_stats(text)
    return symbol_count / total_len > 0.1

def filter_alpha_proportion(text):
    alpha_count, _, _, total_len = _char_stats(text)
    return alpha_count / total_len < 0.5

def filter_punctuation_proportion(text):
    _, _, punct_count, total_len = _char_stats(text)
    return punct_count / total_len > 0.2
