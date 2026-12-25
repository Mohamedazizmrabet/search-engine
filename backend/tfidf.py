"""Simple term-frequency and inverse-document-frequency helpers."""

import math


def compute_tf(documents: dict) -> dict:
    """Count occurrences of every term in each document."""
    term_frequencies = {}
    for document_id in documents:
        counts = {}
        for term in documents[document_id]:
            if term in counts:
                counts[term] = counts[term] + 1
            else:
                counts[term] = 1
        term_frequencies[document_id] = counts
    return term_frequencies


def compute_df(term_frequencies: dict) -> dict:
    """Count the number of documents containing each term."""
    document_frequencies = {}
    for document_id in term_frequencies:
        for term in term_frequencies[document_id]:
            if term in document_frequencies:
                document_frequencies[term] = document_frequencies[term] + 1
            else:
                document_frequencies[term] = 1
    return document_frequencies


def compute_idf(document_frequencies: dict, document_count: int) -> dict:
    """Calculate idf as log10(N / df) for each term."""
    inverse_frequencies = {}
    for term in document_frequencies:
        inverse_frequencies[term] = math.log10(document_count / document_frequencies[term])
    return inverse_frequencies


def compute_tfidf(term_frequencies: dict, inverse_frequencies: dict) -> dict:
    """Multiply each term frequency by that term's inverse-document frequency."""
    weights_by_document = {}
    for document_id in term_frequencies:
        weights = {}
        for term in term_frequencies[document_id]:
            weights[term] = term_frequencies[document_id][term] * inverse_frequencies[term]
        weights_by_document[document_id] = weights
    return weights_by_document
