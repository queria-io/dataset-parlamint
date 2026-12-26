"""ParlaMint のデータパイプライン。

1. parlamint: 29 の議会の発言を取得し、data/ に Parquet で書く
2. dbt: dbt ビルド
"""

import logging
import shutil
from pathlib import Path

from dbt.cli.main import dbtRunner

from pipelines import parlamint

logging.basicConfig(level=logging.INFO, format="%(message)s")

DATA = Path("data")


def dbt_build():
    dbt = dbtRunner()
    for command in (["deps"], ["build"], ["docs", "generate"]):
        if not dbt.invoke(command).success:
            raise SystemExit(f"dbt {' '.join(command)} failed")


def fetch(codes=parlamint.PARLIAMENTS):
    shutil.rmtree(DATA, ignore_errors=True)
    parlamint.fetch_all(DATA, codes)


if __name__ == "__main__":
    fetch()
    dbt_build()
