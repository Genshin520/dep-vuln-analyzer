import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path


def normalize_name(name: str) -> str:
    return (name or "").strip().lower()


def parse_requirements(file_path: Path) -> list[dict]:
    dependencies = []
    for line in file_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = re.match(r"([A-Za-z0-9_.-]+)\s*(==|>=|<=|~=|>|<)?\s*([A-Za-z0-9*_.-]+)?", line)
        if not match:
            continue
        dependencies.append(
            {
                "name": normalize_name(match.group(1)),
                "version": match.group(3) or "unknown",
                "scope": "runtime",
            }
        )
    return dependencies


def parse_package_json(file_path: Path) -> dict:
    data = json.loads(file_path.read_text(encoding="utf-8"))
    dependencies = []
    for group_name in ("dependencies", "devDependencies"):
        for name, version in data.get(group_name, {}).items():
            dependencies.append(
                {
                    "name": normalize_name(name),
                    "version": version.lstrip("^~"),
                    "scope": "dev" if group_name == "devDependencies" else "runtime",
                }
            )
    return {
        "service_name": normalize_name(data.get("name", file_path.parent.name)),
        "version": data.get("version", "unknown"),
        "dependencies": dependencies,
    }


def _strip_namespace(tag: str) -> str:
    return tag.split("}", 1)[-1]


def parse_pom_xml(file_path: Path) -> dict:
    tree = ET.parse(file_path)
    root = tree.getroot()

    def first_text(parent, tag_name):
        for child in parent:
            if _strip_namespace(child.tag) == tag_name and child.text:
                return child.text.strip()
        return None

    artifact_id = None
    version = None
    dependencies = []

    for child in root:
        name = _strip_namespace(child.tag)
        if name == "artifactId" and artifact_id is None and child.text:
            artifact_id = child.text.strip()
        elif name == "version" and version is None and child.text:
            version = child.text.strip()
        elif name == "dependencies":
            for dep in child:
                if _strip_namespace(dep.tag) != "dependency":
                    continue
                group_id = first_text(dep, "groupId") or "unknown"
                dep_artifact = first_text(dep, "artifactId") or "unknown"
                dep_version = first_text(dep, "version") or "unknown"
                dependencies.append(
                    {
                        "name": normalize_name(f"{group_id}:{dep_artifact}"),
                        "version": dep_version,
                        "scope": first_text(dep, "scope") or "runtime",
                    }
                )

    return {
        "service_name": normalize_name(artifact_id or file_path.parent.name),
        "version": version or "unknown",
        "dependencies": dependencies,
    }
