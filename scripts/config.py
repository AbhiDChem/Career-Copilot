import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
PROMPTS_DIR = PROJECT_ROOT / "prompts"

TARGET_COMPANIES = [
    "Micron",
    "Shell",
    "Neste",
    "A*STAR",
    "GlobalFoundries",
    "ExxonMobil",
    "Applied Materials",
    "GSK",
    "Lonza",
]

TARGET_KEYWORDS = [
    "chemical engineering",
    "process engineering",
    "materials",
    "membrane",
    "adsorption",
    "semiconductor",
    "sustainability",
    "carbon capture",
    "research",
    "r&d",
    "characterization",
    "manufacturing",
]

CANDIDATE_PROFILE = """
Based in Singapore with a Chemical and Biomolecular Engineering research background.
Likely interested in research, sustainability, process engineering, materials, carbon capture,
semiconductors, and applied industrial innovation roles.
Likely strengths include literature review, lab research, data analysis, scientific writing,
materials characterization, and experimental problem solving.
""".strip()


def read_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_json_file(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def load_json_file(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def get_env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def parse_service_account_json(value: str) -> dict[str, Any]:
    value = value.strip()
    if not value:
        raise ValueError("GOOGLE_SERVICE_ACCOUNT_JSON is empty.")

    possible_path = Path(value)
    if possible_path.exists():
        return json.loads(possible_path.read_text(encoding="utf-8"))

    return json.loads(value)
