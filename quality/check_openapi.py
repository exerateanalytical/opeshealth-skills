"""Validate this package's OpenAPI document and its offline JSON Schema references."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

from jsonschema import Draft202012Validator
from openapi_spec_validator import OpenAPIV31SpecValidator

ROOT = Path(__file__).resolve().parents[1]


def references(node):
    if isinstance(node, list):
        for item in node:
            yield from references(item)
    elif isinstance(node, dict):
        if "$ref" in node:
            yield node["$ref"]
        for value in node.values():
            yield from references(value)


def resolve_pointer(document, fragment, source):
    """The package uses RFC 6901 pointers with no named JSON Schema anchors."""
    pointer = unquote(fragment)
    if not pointer:
        return document
    if not pointer.startswith("/"):
        raise ValueError(f"{source}: expected a local JSON Pointer in #{fragment}")
    current = document
    for encoded_token in pointer[1:].split("/"):
        token = encoded_token.replace("~1", "/").replace("~0", "~")
        if isinstance(current, list):
            if not token.isdecimal() or (len(token) > 1 and token.startswith("0")):
                raise ValueError(f"{source}: invalid array index in #{fragment}")
            current = current[int(token)]
        else:
            current = current[token]
    return current


def validate_package(document_path, package_root):
    """Bind relative references to their owning file and fail on missing definitions."""
    path, root = document_path.resolve(), package_root.resolve()
    if not path.is_relative_to(root):
        raise ValueError("API document must be under its package root")
    documents = {path: json.loads(path.read_text(encoding="utf-8"))}
    pending = [path]
    checked = 0
    while pending:
        owner = pending.pop()
        document = documents[owner]
        if owner != path:
            Draft202012Validator.check_schema(document)
        for ref in references(document):
            parts = urlsplit(ref)
            if parts.scheme or parts.netloc or parts.query or unquote(parts.path).startswith("/"):
                raise ValueError(f"{owner}: external reference is unavailable in the offline package: {ref}")
            target = (owner.parent / unquote(parts.path)).resolve() if parts.path else owner
            if not target.is_relative_to(root):
                raise ValueError(f"{owner}: reference escapes the package: {ref}")
            if target not in documents:
                documents[target] = json.loads(target.read_text(encoding="utf-8"))
                pending.append(target)
            try:
                resolve_pointer(documents[target], parts.fragment, owner)
            except (IndexError, KeyError, TypeError, ValueError) as error:
                raise ValueError(f"{owner}: unresolved reference {ref}") from error
            checked += 1
    # Local containment is checked before any spec library sees a reference.
    OpenAPIV31SpecValidator(documents[path], base_uri=path.as_uri()).validate()
    return len(documents) - 1, checked


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Path to the extracted skills repository")
    args = parser.parse_args()
    schemas, pointers = validate_package(args.root / "contracts" / "openapi.json", args.root)
    print(f"OpenAPI 3.1 and {schemas} external schemas passed; resolved {pointers} references offline.")
