"""Collect the November 2026 sarpanch exports listed in ChunavData's archive."""

import argparse
import csv
import hashlib
import json
import logging
from pathlib import Path
from urllib.parse import urlparse

from archive import download, run_log, save_csv, verify

from local_elections_rajasthan.paths import DATA

COLLECTION = DATA / "collections" / "chunavdata_sarpanch_2026"
RAW = COLLECTION / "raw"
INDEX = RAW / "documents.json"
INDEX_URL = "https://chunavdata.com/api/v1/documents.json"
INDEX_HASH = "3592a509aa4f1084ab8b06462acde1f28f9634b708e14d85cec8b7747e7ec057"
LEDGER = COLLECTION / "files.csv"


def inventory():
    content = INDEX.read_bytes()
    if hashlib.sha256(content).hexdigest() != INDEX_HASH:
        raise ValueError("Archive index differs from the November 20 snapshot")
    records = {}
    for doc in json.loads(content)["documents"]:
        name = doc["filenameOriginal"]
        if doc["collection"] != "portal-result-exports" or not name.startswith(
            "WinnerSarpanch_"
        ):
            continue
        if (
            name != Path(name).name
            or name in records
            or urlparse(doc["fileUrl"]).netloc != "docs.chunavdata.com"
            or "64 OCT-NOV 2026" not in doc["fetchMethod"]
        ):
            raise ValueError(f"Unexpected archive entry: {name}")
        _, district, samiti = Path(name).stem.split("_", 2)
        records[name] = dict(
            source_file=name,
            district_raw=district,
            samiti_raw=samiti,
            url=doc["fileUrl"],
            archive_captured_at=doc["fetchedAtUtc"],
            bytes=doc["bytes"],
            sha256=doc["sha256"],
            fetched_at_utc="",
            download_status="pending",
            parse_status="pending",
            winner_rows="",
        )
    if len(records) != 453:
        raise ValueError(f"Expected 453 archived files, found {len(records)}")
    if LEDGER.exists():
        with LEDGER.open(newline="", encoding="utf-8") as previous:
            for row in csv.DictReader(previous):
                entry = records[row["source_file"]]
                for key in (
                    "fetched_at_utc",
                    "download_status",
                    "parse_status",
                    "winner_rows",
                ):
                    entry[key] = row[key]
    return records


def checkpoint(records):
    save_csv(LEDGER, records.values(), next(iter(records.values())).keys())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", help="Collect one original filename for inspection")
    args = parser.parse_args()
    with run_log("download", COLLECTION) as event:
        RAW.mkdir(exist_ok=True)
        if not INDEX.exists():
            download(INDEX_URL, INDEX, INDEX_HASH, None, event)
        records = inventory()
        selected = [records[args.file]] if args.file else records.values()
        checkpoint(records)
        failed = 0
        for row in selected:
            path = RAW / row["source_file"]
            try:
                if path.exists():
                    verify(path.read_bytes(), row["sha256"], row["bytes"])
                else:
                    row["fetched_at_utc"] = download(
                        row["url"], path, row["sha256"], row["bytes"], event
                    )
                row["download_status"] = "downloaded"
            except (OSError, ValueError) as exc:
                row.update(
                    download_status="error", parse_status="pending", winner_rows=""
                )
                failed += 1
                event(
                    "file_unresolved",
                    logging.ERROR,
                    source_file=path.name,
                    error=repr(exc),
                )
            checkpoint(records)
        if failed:
            raise SystemExit(f"{failed} unresolved files; see events.jsonl")


if __name__ == "__main__":
    main()
