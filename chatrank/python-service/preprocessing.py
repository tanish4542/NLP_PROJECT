"""Reusable text preprocessing for ChatRank."""

import os
import re
from typing import Iterable, List

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

try:
    from nltk.stem import PorterStemmer, WordNetLemmatizer
except ImportError:
    PorterStemmer = None
    WordNetLemmatizer = None


TOKEN_PATTERN = re.compile(r"[^\W_]+(?:[^\W_]*)", re.UNICODE)
_porter = PorterStemmer() if PorterStemmer is not None else None
_lemmatizer = WordNetLemmatizer() if WordNetLemmatizer is not None else None
_wordnet_available = False


def _check_wordnet() -> bool:
    global _wordnet_available
    if _wordnet_available:
        return True
    if _lemmatizer is None:
        return False
    try:
        from nltk.corpus import wordnet
        wordnet.synsets("information")
        _wordnet_available = True
    except Exception:
        try:
            import nltk
            local_data = os.path.join(os.path.dirname(__file__), ".cache", "nltk_data")
            os.makedirs(local_data, exist_ok=True)
            if local_data not in nltk.data.path:
                nltk.data.path.insert(0, local_data)
            nltk.download("wordnet", quiet=True, download_dir=local_data)
            from nltk.corpus import wordnet
            wordnet.synsets("information")
            _wordnet_available = True
        except Exception:
            _wordnet_available = False
    return _wordnet_available


def preprocessing_config() -> dict:
    return {
        "stemming": os.getenv("ENABLE_STEMMING", "true").lower() in {"1", "true", "yes"},
        "lemmatization": os.getenv("ENABLE_LEMMATIZATION", "true").lower() in {"1", "true", "yes"},
        "remove_stop_words": os.getenv("REMOVE_STOP_WORDS", "true").lower() in {"1", "true", "yes"},
    }


def normalize_text(text: str) -> str:
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r"[_]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def tokenize(text: str) -> List[str]:
    normalized = normalize_text(text)
    return re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", normalized)


def preprocess_text(
    text: str,
    stemming: bool = None,
    lemmatization: bool = None,
    remove_stop_words: bool = None,
) -> str:
    config = preprocessing_config()
    stemming = config["stemming"] if stemming is None else stemming
    lemmatization = config["lemmatization"] if lemmatization is None else lemmatization
    remove_stop_words = config["remove_stop_words"] if remove_stop_words is None else remove_stop_words

    tokens = tokenize(text)
    processed: List[str] = []
    use_wordnet = lemmatization and _check_wordnet()

    for token in tokens:
        if remove_stop_words and token in ENGLISH_STOP_WORDS:
            continue
        if use_wordnet:
            token = _lemmatizer.lemmatize(token)
        if stemming and _porter is not None:
            token = _porter.stem(token)
        processed.append(token)

    return " ".join(processed)
