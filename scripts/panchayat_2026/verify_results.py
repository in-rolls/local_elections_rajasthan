"""Compare published 2026 rows with their archived sources and party totals."""

import csv
import hashlib
import json
from collections import Counter
from html.parser import HTMLParser

import pandas as pd
import pyarrow.parquet as pq
from download_councils import COLLECTION as COUNCILS
from download_sarpanch import COLLECTION as SARPANCH

from local_elections_rajasthan.paths import MANIFEST, RELEASE

YEAR = RELEASE / "2026"
SOURCE_COLUMNS = [
    "source_row",
    "gp_raw",
    "reserved_raw",
    "candidate_count",
    "unopposed",
    "electors",
    "votes_polled",
    "votes_rejected",
    "votes_valid",
    "poll_pct",
    "winner_name",
    "pledge_label",
    "winner_votes",
    "runner_up_name",
    "runner_up_votes",
    "nota_votes",
    "votes_tendered",
]


class PrintedRows(HTMLParser):
    """Read source cells with the standard library independently of lxml."""

    def __init__(self):
        super().__init__()
        self.rows = []
        self.cell = None
        self.row = []
        self.link = {}

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
            self.link = {}
        elif tag == "td":
            self.cell = []
        elif tag == "a" and self.cell is not None:
            self.link = dict(attrs)

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag == "td":
            self.row.append("".join(self.cell).strip())
            self.cell = None
        elif tag == "tr" and self.row:
            self.rows.append((self.row, self.link))


def verify_sarpanch():
    winners = pq.read_table(YEAR / "sarpanch_winners.parquet").to_pylist()
    indexed = {(r["source_file"], r["source_row"]): r for r in winners}
    if len(indexed) != len(winners):
        raise ValueError("Duplicate sarpanch source rows")
    for path in sorted((SARPANCH / "raw").glob("*.xls")):
        parser = PrintedRows()
        parser.feed(path.read_text(encoding="utf-8-sig"))
        parser.close()
        for cells, link in parser.rows:
            key = path.name, int(cells[0])
            row = indexed.pop(key)
            if (row["pledge_path"], row["pledge_command_argument"]) != (
                link.get("href"),
                link.get("commandargument"),
            ):
                raise ValueError(f"{key}: pledge link differs")
            for column, cell in zip(SOURCE_COLUMNS, cells, strict=True):
                actual = row[column]
                expected = cell
                if column == "unopposed":
                    expected = {"YES": True, "NO": False}[cell]
                elif isinstance(actual, (int, float)):
                    expected = type(actual)(cell)
                elif actual is None and not cell:
                    expected = None
                if actual != expected:
                    raise ValueError(f"{key} {column}: {actual!r} != {expected!r}")
    if indexed:
        raise ValueError("Released sarpanch rows absent from the source")
    return len(winners)


def verify_councils():
    wards = pd.read_parquet(YEAR / "council_ward_results.parquet")
    bodies = pd.read_parquet(YEAR / "council_bodies.parquet")
    linked = wards.merge(bodies, on="body_key", validate="many_to_one")
    if len(linked) != len(wards) or len(linked) != 8793:
        raise ValueError("Incomplete ward-to-body join")
    rows = pd.read_parquet(YEAR / "council_party_report_rows.parquet")
    counts = pd.read_parquet(YEAR / "council_party_counts.parquet")
    keys = ["source_file", "source_row"]
    joined = rows.merge(counts, on=keys, validate="one_to_many")
    if len(joined) != len(counts) or len(joined[keys].drop_duplicates()) != len(rows):
        raise ValueError("Party counts and report rows do not join completely")
    aliases = {"Congress": "INC", "Independent": "IND", "CPI(M)": "CPIM"}
    named = Counter(
        (r.office, int(r.body_id), aliases.get(r.winner_party, r.winner_party))
        for r in linked.dropna(subset=["body_id"]).itertuples()
    )
    body_counts = joined.query('scope == "body" and measure == "seats_won"')
    for r in body_counts.itertuples():
        key = r.office, int(r.body_id), r.party_code
        if named.pop(key, 0) != r.count:
            raise ValueError(f"{key}: ward winners differ from party report")
    if named:
        raise ValueError(f"Missing parties in body reports: {named}")
    for key, group in joined.groupby(["office", "measure", "party_code"]):
        totals = set(group.loc[group.scope == "state", "count"])
        for scope in ("body", "district"):
            if totals != {group.loc[group.scope == scope, "count"].sum()}:
                raise ValueError(
                    f"{key}: {scope} figures differ from printed state total"
                )
    return len(wards), len(body_counts)


def main():
    for collection in (SARPANCH, COUNCILS):
        with (collection / "files.csv").open(encoding="utf-8", newline="") as stream:
            for entry in csv.DictReader(stream):
                path = collection / "raw" / entry["source_file"]
                content = path.read_bytes()
                if len(content) != int(entry["bytes"]) or (
                    hashlib.sha256(content).hexdigest() != entry["sha256"]
                ):
                    raise ValueError(f"{path}: source differs from receipt")
    manifest = json.loads(MANIFEST.read_bytes())
    for path in YEAR.glob("*.parquet"):
        info = manifest[path.relative_to(RELEASE).as_posix()]
        if hashlib.sha256(path.read_bytes()).hexdigest() != info["sha256"]:
            raise ValueError(f"{path}: release differs from manifest")
    village_rows = verify_sarpanch()
    wards, party_counts = verify_councils()
    print(
        f"Matched {village_rows:,} village rows to raw HTML, linked {wards:,} "
        f"council wards and reconciled {party_counts:,} body-level party seat counts."
    )


if __name__ == "__main__":
    main()
