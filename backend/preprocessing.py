"""English text preprocessing shared by indexing and search."""

import re
import unicodedata

from nltk.corpus import stopwords
from nltk.stem import PorterStemmer


def lowercase(text: str) -> str:
    """Convert the input text to lowercase."""
    return text.lower()


def remove_accents_and_ligatures(text: str) -> str:
    """Apply NFKD normalization and remove combining accent marks."""
    decomposed = unicodedata.normalize("NFKD", text)
    result = ""
    for character in decomposed:
        if unicodedata.category(character) != "Mn":
            result = result + character
    return result


def tokenize(text: str) -> list[str]:
    """Split text into lowercase English alphabetic tokens."""
    return re.findall(r"[a-z]+", text)


def remove_stopwords(tokens: list[str]) -> list[str]:
    """Remove NLTK English stopwords and single-character tokens."""
    english_stopwords = stopwords.words("english")
    kept_tokens = []
    for token in tokens:
        if len(token) > 1 and token not in english_stopwords:
            kept_tokens.append(token)
    return kept_tokens


def stem(tokens: list[str]) -> list[str]:
    """Reduce tokens with the NLTK Porter stemmer."""
    stemmer = PorterStemmer()
    stems = []
    for token in tokens:
        stems.append(stemmer.stem(token))
    return stems


def process(text: str) -> list[str]:
    """Run lowercase, normalization, tokenization, stopword removal, and stemming."""
    text = lowercase(text)
    text = remove_accents_and_ligatures(text)
    tokens = tokenize(text)
    tokens = remove_stopwords(tokens)
    return stem(tokens)
