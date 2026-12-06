"""Read JSON data files into validated domain models. Invalid data fails loudly here."""

from pathlib import Path

from pydantic import TypeAdapter

from reste_a_charge.domain import CoverageTable, Rule

DATA_DIR = Path(__file__).resolve().parents[3] / "data"

_RULES = TypeAdapter(list[Rule])


def load_coverage_table(table_id: str, data_dir: Path = DATA_DIR) -> CoverageTable:
    """Load data/coverage/<table_id>.json."""
    path = data_dir / "coverage" / f"{table_id}.json"
    return CoverageTable.model_validate_json(path.read_text(encoding="utf-8"))


def load_rules(data_dir: Path = DATA_DIR) -> list[Rule]:
    """Load every data/rules/*.json file; rule ids must be unique across files."""
    rules: list[Rule] = []
    for path in sorted((data_dir / "rules").glob("*.json")):
        rules.extend(_RULES.validate_json(path.read_text(encoding="utf-8")))
    ids = [r.id for r in rules]
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        raise ValueError(f"duplicate rule ids: {duplicates}")
    return rules
