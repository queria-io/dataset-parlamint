"""ParlaMint 5.0 を CLARIN.SI から取得し、議会ごとに Parquet にする。

配布元は議会ごとに 1 つの tar.gz（合計 約 6 GB）。1 つずつ取得し、変換したら消す。中身は次の 3 種類を読む。

- <会議>-meta-en.tsv: 発言ごとの発言者・政党・話題（英語）
- <会議>.txt: 発言の本文（元の言語）
- <会議>.xml: 会議録の出典の URL（先頭の teiHeader だけを読む）
"""

import logging
import re
import tarfile
from collections.abc import Iterator
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from shared.fetch import download, replacing

logger = logging.getLogger(__name__)

USER_AGENT = "queria-dataset-parlamint"
BASE = "https://www.clarin.si/repository/xmlui/bitstream/handle/11356/2004"
PARLIAMENTS = (
    "AT BA BE BG CZ DK EE ES ES-CT ES-GA ES-PV FI FR GB GR HR HU IS IT LV NL NO PL PT RS SE SI TR UA"
).split()

HEADER_BYTES = 65_536
SOURCE_URL = re.compile(r'<idno type="URI"(?: subtype="(?!handle)[^"]*")?>\s*([^<\s]+)\s*</idno>')
AREA = re.compile(r"^- (?:Country|Autonomous region): \S+ \((.+)\)", re.M)


def tsv(body: bytes) -> list[list[str]]:
    """引用符を特別扱いしない TSV を読む。本文には U+2028 などが入るので、改行は LF だけで分ける。"""
    return [line.split("\t") for line in body.decode("utf-8").rstrip("\n").split("\n")]


def restore_tab(row: list[str], width: int) -> list[str]:
    """発言者が不明の行は、配布元のファイルで最後の 2 列（生年と話題）の間のタブが抜けていて「-Other」になる。"""
    if len(row) == width - 1 and row[-1].startswith("-"):
        return [*row[:-1], "-", row[-1][1:]]
    return row


def speeches(meta: bytes, text: bytes) -> list[dict]:
    """1 つの会議の発言。メタデータと本文の発言 ID が一致しなければ止める。"""
    header, *rows = tsv(meta)
    texts = {row[0]: row[1] if len(row) > 1 else "" for row in tsv(text) if row[0]}
    records = [dict(zip(header, restore_tab(row, len(header)), strict=True)) for row in rows]
    if [r["ID"] for r in records] != list(texts):
        raise ValueError(f"{records[0]['Text_ID']}: メタデータと本文の発言 ID が違う")
    return [r | {"Order": i, "Text": texts[r["ID"]]} for i, r in enumerate(records, 1)]


def source_url(header: str) -> str | None:
    """会議録の出典の URL。teiHeader の sourceDesc にある。"""
    description = header.partition("<sourceDesc>")[2].partition("</sourceDesc>")[0]
    match = SOURCE_URL.search(description)
    return match[1].replace("&amp;", "&") if match else None


def members(archive: Path) -> Iterator[tuple[str, str, bytes]]:
    """(種類, 会議の ID, 中身) を順に返す。"""
    with tarfile.open(archive, "r|gz") as tar:
        for member in tar:
            path = Path(member.name)
            if not member.isfile():
                continue
            if path.name.startswith("README-"):
                yield "readme", "", tar.extractfile(member).read()
            elif not re.fullmatch(r"\d{4}", path.parent.name):
                continue
            elif path.name.endswith("-meta-en.tsv"):
                yield "meta", path.name.removesuffix("-meta-en.tsv"), tar.extractfile(member).read()
            elif path.suffix == ".txt":
                yield "text", path.stem, tar.extractfile(member).read()
            elif path.suffix == ".xml":
                yield "xml", path.stem, tar.extractfile(member).read(HEADER_BYTES)


def convert(code: str, archive: Path, data: Path) -> dict:
    """1 つの議会の発言と会議を Parquet にし、議会の行を返す。"""
    waiting: dict[str, dict[str, bytes]] = {}
    urls: dict[str, str | None] = {}
    area, count, schema = None, 0, None
    speeches_path, meetings_path = data / f"speeches/{code}.parquet", data / f"meetings/{code}.parquet"
    for path in (speeches_path, meetings_path):
        path.parent.mkdir(parents=True, exist_ok=True)

    with replacing(speeches_path) as partial, partial.open("wb") as sink:
        writer = None
        for kind, meeting, body in members(archive):
            if kind == "readme":
                area = AREA.search(body.decode("utf-8"))[1]
                continue
            if kind == "xml":
                urls[meeting] = source_url(body.decode("utf-8", "ignore"))
                continue
            waiting.setdefault(meeting, {})[kind] = body
            if len(waiting[meeting]) < 2:
                continue
            table = pa.Table.from_pylist(speeches(**waiting.pop(meeting)), schema=schema)
            if writer is None:
                schema = table.schema
                writer = pq.ParquetWriter(sink, schema, compression="zstd")
            writer.write_table(table)
            count += table.num_rows
        if waiting or writer is None or area is None:
            raise ValueError(f"{code}: 対になるファイルが無い会議か、国や地域の名前の無い README がある")
        writer.close()

    pq.write_table(
        pa.table({"parliament_code": [code] * len(urls), "meeting_id": list(urls), "source_url": list(urls.values())}),
        meetings_path,
    )
    logger.info("%s: %d speeches, %d meetings", code, count, len(urls))
    return {"parliament_code": code, "area_name": area}


def fetch_all(data: Path, codes: list[str] = PARLIAMENTS) -> None:
    rows = []
    for code in codes:
        url, archive = f"{BASE}/ParlaMint-{code}.tgz", data / f"{code}.tgz"
        data.mkdir(parents=True, exist_ok=True)
        download(url, archive, user_agent=USER_AGENT, timeout=600)
        rows.append(convert(code, archive, data) | {"file_url": url, "file_bytes": archive.stat().st_size})
        archive.unlink()
    pq.write_table(pa.Table.from_pylist(rows), data / "parliaments.parquet")
