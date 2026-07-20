import string

def contains_any_word(text: str, trigger_words: set[str]) -> bool:
    words = {word.strip(string.punctuation).lower() for word in text.split()}
    return bool(words & trigger_words)