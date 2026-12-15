"""Validate individual synthetic examples plus complete project fixture."""
from pathlib import Path
from validate_project import read, schema_validate, validate_project
root=Path(__file__).resolve().parents[1]
for kind in ("config","task","handoff","review","feedback","policy","run"):
    schema_validate(kind,read(root/"examples"/f"{kind}.json"))
validate_project(root/"examples/project")
print("PASS: 7 individual schemas and synthetic project chain")
