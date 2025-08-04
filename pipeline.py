from filters import gopher_rules as g
from filters import roots_rules as r
from filters import c4_rules as c
from parameters_filtering import parameters_filtering
from flag_words import flag_words
from stopwords import stopwords


def apply_all_filters(text, lang):
    params = parameters_filtering.get(lang) or parameters_filtering["default"]
    flagged = flag_words.get(lang) or flag_words.get("en") or []

    # Preprocess (applies to all)
    text = c.filter_non_terminal_punctuation_lines(text)
    text = c.filter_javascript_warning_lines(text)
    text = g.filter_average_word_length(
            text , 
            max_length = params['length_word_max_cutoff']
        )

    # Compute shared stats once
    stats = r.analyze_text(text, flagged_words=flagged, lang=lang)

    return {
        # Gopher Rules
        'filter_symbol_proportion': g.filter_symbol_proportion(text),
        'filter_alpha_proportion': g.filter_alpha_proportion(text),
        'filter_punctuation_proportion': g.filter_punctuation_proportion(text),

        # Roots Rules
        'filter_high_character_repetition': r.filter_high_character_repetition(
            text,
            repetition_length=params["character_repetition_length"],
            max_cutoff=params["character_repetition_max_cutoff"],
            lang=lang
        ),
        'filter_high_word_repetition': r.filter_high_word_repetition(
            stats,
            repetition_length=params["word_repetition_length"],
            max_cutoff=params["word_repetition_max_cutoff"]
        ),
        'filter_high_special_char_ratio': r.filter_high_special_char_ratio(
            stats,
            max_cutoff=params["special_characters_max_cutoff"]
        ),
        'filter_low_closed_class_word_ratio': r.filter_low_closed_class_word_ratio(
            stats,
            min_cutoff=params["stopwords_min_cutoff"]
        ),
        'filter_high_flagged_word_ratio': r.filter_high_flagged_word_ratio(
            stats,
            max_cutoff=params["flagged_words_max_cutoff"]
        ),
        'filter_low_word_count': r.filter_low_word_count(
            stats,
            min_words=params["number_words_min_cutoff"]
        ),
        'filter_high_word_count': r.filter_high_word_count(
            stats,
            max_words=params["number_words_max_cutoff"]
        ),
        'filter_high_perplexity': r.filter_high_perplexity(
            text,
            max_perplexity=params["perplexity_max_cutoff"],
            lang=lang
        ),

        # C4 Filters
        'filter_less_sentence_pages': c.filter_less_sentence_pages(text),
        'filter_less_word_lines': c.filter_less_word_lines(text),
        'filter_lorem_ipsum_pages': c.filter_lorem_ipsum_pages(text),
        'filter_code_snippet_pages': c.filter_code_snippet_pages(text),
        'filter_duplicate_three_sentence_spans': c.filter_duplicate_three_sentence_spans(text),
    }


def passed_all(filters):
    return not any(filters.values())
