import json
import sys
from pathlib import Path

from __PACKAGE_NAME__.main import create_app


def export_openapi_schema(output_path: Path | None = None) -> str:
    app = create_app()
    schema_json = json.dumps(app.openapi(), indent=2) + "\n"
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(schema_json, encoding="utf-8")
    return schema_json


def main() -> None:
    if len(sys.argv) > 1:
        export_openapi_schema(Path(sys.argv[1]))
    else:
        sys.stdout.write(export_openapi_schema())


if __name__ == "__main__":
    main()
