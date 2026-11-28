"""Export the OpenAPI schema to stdout or a file.

Usage: uv run python scripts/export_openapi.py [output_path]
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app  # noqa: E402


def main() -> None:
    schema = json.dumps(app.openapi(), indent=2, ensure_ascii=False)
    if len(sys.argv) > 1:
        out = Path(sys.argv[1])
        out.write_text(schema + "\n", encoding="utf-8")
        print(f"Wrote {out}", file=sys.stderr)
    else:
        print(schema)


if __name__ == "__main__":
    main()
