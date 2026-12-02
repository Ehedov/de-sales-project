"""Tam ETL pipeline: extract -> transform -> load -> SQL analitika -> qrafiklər."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

import analysis  # noqa: E402
import extract  # noqa: E402
import load  # noqa: E402
import transform  # noqa: E402
import visualize  # noqa: E402

STEPS = [("Extract", extract.main), ("Transform", transform.main), ("Load", load.main),
         ("SQL analitika", analysis.main), ("Vizualizasiya", visualize.main)]

if __name__ == "__main__":
    for i, (name, fn) in enumerate(STEPS, 1):
        print(f"\n{'=' * 60}\n[{i}/{len(STEPS)}] {name}\n{'=' * 60}")
        fn()
    print("\nPipeline uğurla başa çatdı.")
