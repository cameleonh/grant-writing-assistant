from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_DIRS = {".git", ".private", ".venv", "__pycache__", "build", "dist", "grant_writing_assistant.egg-info"}
TEXT_SUFFIXES = {".md", ".py", ".toml", ".yaml", ".yml", ".json", ".txt", ".lock"}
ALLOWED_EXTENSIONLESS = {"LICENSE", ".gitignore"}
PRIVATE_PATTERNS = {
    "application identifier": re.compile(r"\bNIHR\d{6,}\b", re.I),
    "private-derived declaration": re.compile(r"derived (?:locally )?from a private", re.I),
}


def public_files():
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in EXCLUDED_DIRS for part in path.relative_to(ROOT).parts):
            continue
        yield path


def publication_path_error(relative: Path) -> str | None:
    suffix = relative.suffix.casefold()
    if suffix == ".pdf":
        return f"PDF outside .private: {relative}"
    if suffix == ".json" and (not relative.parts or relative.parts[0] not in {"examples", "profiles"}):
        return f"JSON artifact outside examples/profiles/.private: {relative}"
    if suffix not in TEXT_SUFFIXES and relative.name not in ALLOWED_EXTENSIONLESS:
        return f"unsupported public file type (move to .private or explicitly allow): {relative}"
    return None


def decode_public_text(data: bytes, relative: Path) -> str:
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError(f"allowlisted text file is not valid UTF-8: {relative}") from exc


def main() -> None:
    errors: list[str] = []
    for path in public_files():
        relative = path.relative_to(ROOT)
        path_error = publication_path_error(relative)
        if path_error:
            errors.append(path_error)
            continue
        try:
            content = decode_public_text(path.read_bytes(), relative)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        if relative.parts and relative.parts[0] == "profiles":
            continue
        for label, pattern in PRIVATE_PATTERNS.items():
            if pattern.search(content):
                errors.append(f"{label} found in {relative}")
    if errors:
        raise SystemExit("Publication check failed:\n- " + "\n- ".join(errors))
    print("Publication check passed: public tree contains no blocked private artifacts or markers.")


if __name__ == "__main__":
    main()
