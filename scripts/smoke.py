"""Quick end-to-end check of the intake pipeline (no server needed).

Runs two resumes through process(): one strong (should route HOT) and one
sparse (should be held for review). Prints the resulting leads.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.pipeline import process  # noqa: E402

STRONG = """\
Priya Sharma
priya.sharma@example.com
+91 98765 43210

Senior Software Engineer with 6 years of experience.
Skills: Java, Spring Boot, AWS, Docker, Kafka, PostgreSQL
Expected salary: 28 LPA
"""

SPARSE = """\
Hi, I'm interested in the opening. Please find details attached.
Thanks!
"""


def show(label: str, text: str) -> None:
    lead = process(text, source="smoke")
    print(f"\n=== {label} ===")
    print(json.dumps(lead.model_dump(mode="json"), indent=2))


if __name__ == "__main__":
    show("STRONG resume", STRONG)
    show("SPARSE message", SPARSE)
