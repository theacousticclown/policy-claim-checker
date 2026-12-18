"""A small deterministic checker for answer claims against a reference document."""

import re
from typing import Dict, List, Set

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "in", "is", "it", "of", "on", "or", "that", "the", "their", "this",
    "to", "with", "will", "within", "must", "may", "can", "customer",
    "customers", "policy", "request", "requests"
}


def _sentences(text: str) -> List[str]:
    """Split text into simple sentence-like claims."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\\s+|\\n+", text) if part.strip()]


def _terms(text: str) -> Set[str]:
    return {
        word for word in re.findall(r"[a-z0-9]+", text.lower())
        if len(word) > 1 and word not in STOPWORDS
    }


def check_answer(reference_text: str, answer: str) -> List[Dict[str, object]]:
    """Classify each answer sentence using transparent lexical overlap."""
    reference_terms = _terms(reference_text)
    claims = []
    for claim in _sentences(answer):
        claim_terms = _terms(claim)
        if not claim_terms:
            claims.append({
                "claim": claim,
                "verdict": "unsupported",
                "overlap": 0.0,
                "matched_terms": []
            })
            continue

        matched = sorted(claim_terms & reference_terms)
        score = len(matched) / len(claim_terms)

        if score >= 0.70:
            verdict = "supported"
        elif score >= 0.30:
            verdict = "partially_supported"
        else:
            verdict = "unsupported"

        claims.append({
            "claim": claim,
            "verdict": verdict,
            "overlap": round(score, 2),
            "matched_terms": matched
        })
    return claims
