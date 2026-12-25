# ビルドと更新

```bash
git clone https://github.com/queria-io/dataset-shared.git shared  # 更新は git -C shared pull
uv sync
scripts/build.sh   # fdl clone → python main.py → fdl commit
```

公開せずに確かめるときは、一部の議会だけを取得して手元の DuckDB ファイルに作ります。

```bash
uv run python -c "import main; main.fetch(['LV', 'ES-PV'])"
uv run dbt build --profiles-dir ci --vars '{sample: true}'
```

- `pipelines/parlamint.py` が議会ごとの tar.gz（合計 約 6 GB）を 1 つずつ取得し、`data/` に Parquet で書きます。変換が終わった tar.gz は消します
- ParlaMint 5.0 は確定したバージョンなので、定期実行はありません。新しいバージョンが出たら `BASE` の番号と `tests/all_parliaments_are_present.sql` の件数を変えます
