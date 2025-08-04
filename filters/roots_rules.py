import re
from collections import Counter
from stopwords import stopwords

import os
import kenlm
import sentencepiece as spm
from functools import lru_cache


def analyze_text(text, flagged_words, lang):
    sw = stopwords.get(lang) or stopwords.get("en") or []
    CLOSED_WORDS = sw
    word_counts = Counter()
    closed_class_count = 0
    flagged_word_count = 0
    special_char_count = 0
    total_chars = len(text)
    current_char = ''
    repeated_char_count = 1

    words = []
    for i, c in enumerate(text):
        if not c.isalnum() and not c.isspace():
            special_char_count += 1

        if i > 0 and c == current_char:
            repeated_char_count += 1
        else:
            current_char = c
            repeated_char_count = 1

    for word in text.lower().split():
        word_counts[word] += 1
        if word in CLOSED_WORDS:
            closed_class_count += 1
        if word in flagged_words:
            flagged_word_count += 1
        words.append(word)

    total_words = len(words)
    if (len(sw) == 0) :
        closed_class_count = total_words+1 
        
    return {
        'word_counts': word_counts,
        'closed_class_count': closed_class_count,
        'flagged_word_count': flagged_word_count,
        'special_char_count': special_char_count,
        'total_chars': total_chars,
        'total_words': total_words,
    }


def filter_high_character_repetition(text, repetition_length, max_cutoff, **kwargs):
    repeated_matches = re.findall(rf"(.)\1{{{repetition_length},}}", text)
    total_repeated_chars = sum(len(match) for match in repeated_matches)
    return (total_repeated_chars / max(len(text), 1)) > max_cutoff

###
def filter_high_word_repetition(stats, repetition_length, max_cutoff):
    total_words = max(stats.get('total_words', 1), 1)  
    for word, count in stats['word_counts'].items():
        if len(word) >= repetition_length and (count / total_words) > max_cutoff:
            return True
    return False



def filter_high_special_char_ratio(stats, max_cutoff):
    special_char_ratio = stats['special_char_count'] / max(stats['total_words'], 1)
    return special_char_ratio > max_cutoff


def filter_low_closed_class_word_ratio(stats, min_cutoff):
    # closed_class_ratio = stats['closed_class_count'] / max(stats['total_words'], 1)
    # return closed_class_ratio < min_cutoff
    return False


def filter_high_flagged_word_ratio(stats, max_cutoff):
    flagged_ratio = stats['flagged_word_count'] / max(stats['total_words'], 1)
    return flagged_ratio > max_cutoff


def filter_low_word_count(stats, min_words):
    return stats['total_words'] < min_words


def filter_high_word_count(stats, max_words):
    return stats['total_words'] > max_words


# def filter_high_perplexity(text, max_perplexity, **kwargs):
#     perplexity = 1000  # Placeholder for real value
#     return perplexity > max_perplexity


BASE_MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "language_models")

@lru_cache(maxsize=32)
def get_kenlm_model(lang: str):
    model_path = os.path.join(BASE_MODEL_DIR, lang, f"{lang}.arpa.bin")
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"KenLM model not found at {model_path}")
    return kenlm.Model(model_path)

@lru_cache(maxsize=32)
def get_sentencepiece_tokenizer(lang: str):
    spm_path = os.path.join(BASE_MODEL_DIR, lang, f"{lang}.sp.model")
    if not os.path.exists(spm_path):
        raise FileNotFoundError(f"SentencePiece model not found at {spm_path}")
    sp = spm.SentencePieceProcessor()
    sp.load(spm_path)
    return sp

def calculate_perplexity(model, sentencepiece_processor, text):
    pieces = sentencepiece_processor.encode(text, out_type=str)
    if not pieces:
        return float("inf")
    sentence = " ".join(pieces)
    return model.perplexity(sentence)


def filter_high_perplexity(text, max_perplexity, lang="en", **kwargs):
    if (lang != "en"):
        return False 
    try:
        model = get_kenlm_model(lang)
        sp = get_sentencepiece_tokenizer(lang)
        ppl = calculate_perplexity(model, sp, text)
    except Exception as e:
        print(f"Perplexity calc failed for lang={lang}: {e}")
        return True  # conservative fallback: treat as high perplexity
    return ppl > max_perplexity
