#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from grant_writer.profile import require_profile


STOPWORDS = set("""the and of to in a for is on with as by this that are be or an from at it was were we our not have has which their these using will can may into than more also from they been being""".split())
PREFERRED_TERMS = [
    {"term": "evidence synthesis", "category": "grant", "preferred": True},
    {"term": "knowledge mobilisation", "category": "impact", "preferred": True},
    {"term": "patient and public involvement and engagement", "category": "PPIE", "preferred": True},
    {"term": "risk of bias", "category": "quality", "preferred": True},
    {"term": "protocol", "category": "method", "preferred": True},
    {"term": "quality assurance", "category": "quality", "preferred": True},
    {"term": "dissemination", "category": "impact", "preferred": True},
    {"term": "implementation", "category": "impact", "preferred": True},
    {"term": "governance", "category": "management", "preferred": True},
]
AVOID_TERMS = ["proves", "guarantees", "obviously", "very important", "game-changing"]
DEFAULT_REPLACEMENTS = {"a lot of": "many", "really important": "important", "in order to": "to"}
NIHR_SECTIONS = [
    "background and rationale", "aims and objectives", "methodology/plan",
    "knowledge mobilisation, dissemination and impact", "project management",
    "intellectual property and commercialisation", "specific aims",
    "expected outcomes", "risk and mitigation", "patient and public involvement",
]


def extract_document(path: Path) -> dict[str, Any]:
    docling_error = None
    try:
        from docling.document_converter import DocumentConverter
    except ImportError:
        pass
    else:
        try:
            result = DocumentConverter().convert(str(path))
            document = result.document
            markdown = document.export_to_markdown()
            page_items = getattr(document, "pages", {})
            page_count = len(page_items) if hasattr(page_items, "__len__") else 0
            return {"backend": "docling", "pages": [None] * page_count, "text": markdown, "blocks": markdown.split("\n\n")}
        except Exception as exc:
            docling_error = exc

    try:
        from pypdf import PdfReader
    except ImportError as exc:
        if docling_error:
            raise RuntimeError("Docling conversion failed and pypdf fallback is unavailable") from docling_error
        raise RuntimeError("Install docling or pypdf to parse PDF files") from exc

    try:
        document = PdfReader(path)
        pages = [(page.extract_text() or "") for page in document.pages]
    except Exception as fallback_error:
        if docling_error:
            raise ExceptionGroup("Docling and pypdf parsing both failed", [docling_error, fallback_error])
        raise
    result = {"backend": "pypdf", "pages": pages, "text": "\n".join(pages), "blocks": []}
    if docling_error:
        result["fallback"] = {"from": "docling", "error_type": type(docling_error).__name__, "message": str(docling_error)}
    return result


def _terms(text: str, limit: int = 120) -> list[dict[str, Any]]:
    words = re.findall(r"[A-Za-z][A-Za-z'-]+", text.lower())
    counts = Counter(word for word in words if len(word) > 3 and word not in STOPWORDS)
    return [{"term": word, "count": count, "category": "corpus"} for word, count in counts.most_common(limit)]


def _headings(text: str) -> list[str]:
    result = []
    for raw in text.splitlines():
        line = re.sub(r"\s+", " ", raw).strip()
        if not line or len(line) > 140:
            continue
        markdown = re.match(r"^#{1,6}\s+(.+)$", line)
        candidate = markdown.group(1).strip() if markdown else line
        citation_like = bool(re.search(r"\((?:19|20)\d{2}\)|https?://|\bdoi\b", candidate, re.I))
        number_match = re.match(r"^([0-9]+)(?:\.[0-9]+)*[.)]?\s+", candidate)
        numbered = bool(number_match)
        if number_match and int(number_match.group(1)) > 9:
            citation_like = True
        uppercase = bool(re.match(r"^[A-Z][A-Z &:/,-]{5,}$", candidate))
        if (markdown or uppercase or numbered) and not citation_like and candidate not in result:
            result.append(candidate)
    return result


def build_profile(source: Path, metadata: dict[str, str]) -> dict[str, Any]:
    required = ["funder", "programme", "application_id", "domain"]
    missing = [field for field in required if not metadata.get(field)]
    if missing:
        raise ValueError(f"missing profile metadata: {', '.join(missing)}")
    parsed = extract_document(source)
    text = parsed["text"]
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    sentence_lengths = [len(re.findall(r"\b\w+\b", sentence)) for sentence in sentences]
    word_count = max(len(re.findall(r"\b\w+\b", text)), 1)
    future_planning = len(re.findall(r"\b(?:we|our team|the team|the study|the project)\s+(?:will|aim|plan|expect|anticipate)\b", text, re.I))
    hedging = len(re.findall(r"\b(?:may|might|could|likely|suggests?|indicates?|anticipated|potential)\b", text, re.I))
    first_person = len(re.findall(r"\b(?:we|our|us)\b", text, re.I))
    per_1000 = lambda count: round(count * 1000 / word_count, 2)
    return {
        "schema_version": 1,
        "source": source.name,
        "parser": parsed["backend"],
        "parser_fallback": parsed.get("fallback"),
        "document": {"pages": len(parsed["pages"]), "characters": len(text), "words": len(re.findall(r"\b\w+\b", text))},
        "grant_context": {
            **metadata,
            "observed_sections": _headings(text),
        },
        "style": {
            "sentence_word_count_mean": round(sum(sentence_lengths) / max(len(sentence_lengths), 1), 1),
            "sentence_word_count_median": sorted(sentence_lengths)[len(sentence_lengths) // 2] if sentence_lengths else 0,
            "require_future_tense": future_planning > 0,
            "signals_per_1000_words": {
                "future_planning": per_1000(future_planning),
                "hedging": per_1000(hedging),
                "first_person_plural": per_1000(first_person),
            },
            "specificity_contract": {
                "sentence_components": ["actor", "target or population", "method", "output", "decision or use"],
                "minimum_components_when_supported": 3,
                "missing_detail_policy": "use [DETAIL NEEDED] or [EVIDENCE NEEDED] instead of generic filler",
            },
            "generic_phrases_to_avoid": [
                "so that the research remains relevant",
                "support communication of the findings",
                "to relevant audiences",
                "help everyone",
                "make a meaningful difference",
            ],
            "voice": "formal, evidence-led, cautious, implementation-oriented",
            "features": [
                "uses future tense for planned work (We will...)",
                "connects methods to feasibility, relevance, and impact",
                "uses hedging for interpretation (may, likely, will inform)",
                "foregrounds affected communities, equity, policy, and service relevance",
                "uses explicit workstreams, outputs, and governance language",
            ],
            "avoid": ["unsupported certainty", "unqualified causal claims", "marketing language", "invented citations or results"],
        },
        "preferred_terms": PREFERRED_TERMS,
        "avoid_terms": AVOID_TERMS,
        "replacements": DEFAULT_REPLACEMENTS,
        "corpus_terms": _terms(text),
    }


def load_profile(path: Path) -> dict[str, Any]:
    return require_profile(json.loads(path.read_text(encoding="utf-8")))


def style_rewrite(text: str, profile: dict[str, Any]) -> str:
    replacements = profile.get("replacements", DEFAULT_REPLACEMENTS)
    result = text
    for old, new in replacements.items():
        result = re.sub(rf"\b{re.escape(old)}\b", new, result, flags=re.IGNORECASE)
    return result


def check_grant(text: str, rubric: list[str] | None = None, profile: dict[str, Any] | None = None) -> dict[str, Any]:
    rubric = rubric or NIHR_SECTIONS
    lowered = text.lower()
    present = {item: item in lowered for item in rubric}
    claims = re.findall(r"\b(?:we|our)\s+(?:will|aim|expect|anticipate)\b[^.!?]*", text, flags=re.IGNORECASE)
    profile = profile or {}
    avoid_terms = [term for term in profile.get("avoid_terms", []) if term.lower() in lowered]
    preferred = [item.get("term", "") if isinstance(item, dict) else str(item) for item in profile.get("preferred_terms", [])]
    preferred_terms = [term for term in preferred if term and term.lower() in lowered]
    return {"sections": present, "missing_sections": [key for key, value in present.items() if not value], "planned_claim_count": len(claims), "has_citation_marker": bool(re.search(r"\[[0-9]+\]|\([A-Z][^)]*,\s*\d{4}\)", text)), "avoid_terms_found": avoid_terms, "preferred_terms_used": preferred_terms}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    profile_cmd = sub.add_parser("profile")
    profile_cmd.add_argument("pdf", type=Path)
    profile_cmd.add_argument("--out", type=Path, required=True)
    profile_cmd.add_argument("--funder", required=True)
    profile_cmd.add_argument("--programme", required=True)
    profile_cmd.add_argument("--application-id", required=True)
    profile_cmd.add_argument("--domain", required=True)
    check_cmd = sub.add_parser("check")
    check_cmd.add_argument("text", type=Path)
    check_cmd.add_argument("--profile", type=Path)
    rewrite_cmd = sub.add_parser("rewrite")
    rewrite_cmd.add_argument("text", type=Path)
    rewrite_cmd.add_argument("--profile", type=Path, required=True)
    rewrite_cmd.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "profile":
        metadata = {"funder": args.funder, "programme": args.programme, "application_id": args.application_id, "domain": args.domain}
        args.out.write_text(json.dumps(build_profile(args.pdf, metadata), ensure_ascii=False, indent=2), encoding="utf-8")
    elif args.command == "check":
        profile = load_profile(args.profile) if args.profile else None
        print(json.dumps(check_grant(args.text.read_text(encoding="utf-8"), profile=profile), ensure_ascii=False, indent=2))
    else:
        profile = load_profile(args.profile)
        args.out.write_text(style_rewrite(args.text.read_text(encoding="utf-8"), profile), encoding="utf-8")


if __name__ == "__main__":
    main()
