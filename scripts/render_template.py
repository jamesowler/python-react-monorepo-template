#!/usr/bin/env python3
"""Render the Python FastAPI + React TypeScript monorepo template into a target directory."""

from __future__ import annotations

import argparse
import html
import json
import keyword
import re
import shutil
import sys
from datetime import date
from pathlib import Path

TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "template"


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", name.strip().lower()).strip("-")
    if not slug:
        raise ValueError(f"Could not derive a valid project slug from {name!r}")
    return slug


def to_package_name(slug: str) -> str:
    pkg = slug.replace("-", "_")
    if not pkg.isidentifier():
        raise ValueError(f"Derived package name {pkg!r} is not a valid Python identifier; pass --package explicitly.")
    return pkg


def to_title(slug: str) -> str:
    return " ".join(word.capitalize() for word in slug.split("-"))


def to_ruff_target(python_version: str) -> str:
    match = re.fullmatch(r"3\.([1-9][0-9]*)", python_version)
    if not match or int(match[1]) < 12:
        raise ValueError("Expected Python MAJOR.MINOR (3.12 or later, e.g. 3.15)")
    return f"py3{match[1]}"


def toml_string_content(value: str) -> str:
    # JSON's escaped basic strings are valid TOML if DEL is escaped too.
    return json.dumps(value, ensure_ascii=False)[1:-1].replace("\x7f", "\\u007f")


def render_template(
    *,
    dest: Path,
    project_slug: str,
    package_name: str,
    project_title: str,
    project_description: str,
    python_version: str,
    with_pydantic_ai: bool,
    force: bool,
) -> None:
    if not TEMPLATE_DIR.is_dir():
        raise FileNotFoundError(f"Template directory not found: {TEMPLATE_DIR}")

    if not package_name.isidentifier() or keyword.iskeyword(package_name):
        raise ValueError(f"{package_name!r} is not a valid Python package name. Use --package to override it.")
    ruff_target = to_ruff_target(python_version)
    if dest.is_relative_to(TEMPLATE_DIR):
        raise ValueError("Use a destination outside the template directory")

    if dest.exists():
        existing_entries = [p for p in dest.iterdir() if p.name not in {".git", ".env", ".DS_Store"}]
        if existing_entries and not force:
            raise FileExistsError(
                f"Destination {dest} is not empty ({len(existing_entries)} entries). Pass --force to overwrite."
            )
    else:
        dest.mkdir(parents=True, exist_ok=True)

    replacements = {
        "__PROJECT_SLUG__": project_slug,
        "__PACKAGE_NAME__": package_name,
        "__PROJECT_TITLE__": project_title,
        "__PROJECT_DESCRIPTION__": project_description,
        "__PYTHON_VERSION__": python_version,
        "__PYTHON_RUFF_TARGET__": ruff_target,
        "__TITLE_HTML__": html.escape(project_title),
        "__TITLE_JSON__": json.dumps(project_title, ensure_ascii=False)[1:-1],
        "__DESCRIPTION_JSON__": json.dumps(project_description, ensure_ascii=False)[1:-1],
        "__DESCRIPTION_TOML__": toml_string_content(project_description),
        "    # __AI_DEPENDENCY__\n": '    "pydantic-ai>=2.68.0",\n' if with_pydantic_ai else "",
        "__AI_ENV__\n": "\n# LLM / Agent keys\nANTHROPIC_API_KEY=\n" if with_pydantic_ai else "",
        "__AI_DOCS__": "  - `agents/` — Agent prompts and tool definitions.\n" if with_pydantic_ai else "",
        "__CREATED_DATE__": date.today().isoformat(),
    }

    # One pass prevents placeholder-like user text from being reinterpreted.
    tokens = re.compile("|".join(map(re.escape, replacements)))
    for src in TEMPLATE_DIR.rglob("*"):
        if "__pycache__" in src.parts or src.suffix == ".pyc":
            continue
        rel = src.relative_to(TEMPLATE_DIR)
        mapped_parts = [part.replace("__PACKAGE_NAME__", package_name) for part in rel.parts]
        target = dest.joinpath(*mapped_parts)

        if src.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            continue

        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            text = src.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            shutil.copy2(src, target)
            continue

        text = tokens.sub(lambda token: replacements[token[0]], text)

        target.write_text(text, encoding="utf-8")
        shutil.copymode(src, target)

    if with_pydantic_ai:
        agents = dest / "backend" / "src" / package_name / "agents"
        agents.mkdir(exist_ok=True)
        (agents / "__init__.py").touch()


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", required=True, type=Path, help="Target directory for the new monorepo")
    parser.add_argument("--name", required=True, help="Project name or kebab-case slug (e.g. my-app)")
    parser.add_argument("--package", help="Python package name (default: snake_case of --name)")
    parser.add_argument("--title", help="Human-readable project title (default: Title Case of --name)")
    parser.add_argument(
        "--description",
        default="FastAPI + React + SQLite monorepo",
        help="Short project description",
    )
    parser.add_argument("--python-version", default="3.15", help="Python MAJOR.MINOR version (default: 3.15)")
    parser.add_argument(
        "--with-pydantic-ai",
        action="store_true",
        help="Include pydantic-ai dependency, agents/ package, and ANTHROPIC_API_KEY env placeholder",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow rendering into an existing non-empty directory (preserves .git and .env)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    slug = slugify(args.name)
    package = args.package or to_package_name(slug)
    title = args.title or to_title(slug)

    dest = args.dest.expanduser().resolve()
    render_template(
        dest=dest,
        project_slug=slug,
        package_name=package,
        project_title=title,
        project_description=args.description,
        python_version=args.python_version,
        with_pydantic_ai=args.with_pydantic_ai,
        force=args.force,
    )

    sys.stdout.write(
        f"Rendered {slug} (package={package}, python={args.python_version}, "
        f"pydantic_ai={args.with_pydantic_ai}) -> {dest}\n"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError) as exc:
        sys.exit(f"Render failed: {exc}")
