"""Read the archived HTML tables saved with an .xls filename."""

import argparse
import logging
from collections import Counter
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from archive import run_log, save_csv, verify
from download_sarpanch import (
    COLLECTION,
    RAW,
    checkpoint,
    inventory,
)
from lxml import html

from local_elections_rajasthan.paths import RELEASE

# The order matters: a shifted cell can still contain a plausible vote count.
COLUMNS = {
    "SN": ("source_row", pa.int32()),
    "Name Of GramPanchyat": ("gp_raw", pa.string()),
    "Category Of GramPanchyat": ("reserved_raw", pa.string()),
    "Total No. Of Contesting Candidate": ("candidate_count", pa.int32()),
    "Elected Unoppose (Yes/No)": ("unopposed", pa.bool_()),
    "Total Electorate Votes": ("electors", pa.int32()),
    "Total Polled Votes": ("votes_polled", pa.int32()),
    "Rejected Votes": ("votes_rejected", pa.int32()),
    "Total Valid Votes": ("votes_valid", pa.int32()),
    "Poll %": ("poll_pct", pa.float64()),
    "Winner Candidate Name": ("winner_name", pa.string()),
    "View Pledge": ("pledge_path", pa.string()),
    "Vote Secure By Winner": ("winner_votes", pa.int32()),
    "Runnerup Candidate Name": ("runner_up_name", pa.string()),
    "Vote Secure By Runnerup": ("runner_up_votes", pa.int32()),
    "Total No. Of NOTA Count": ("nota_votes", pa.int32()),
    "Tendered Votes": ("votes_tendered", pa.int32()),
}
SCHEMA = pa.schema(
    [(name, pa.string()) for name in ("source_file", "district_raw", "samiti_raw")]
    + list(COLUMNS.values())
    + [(name, pa.string()) for name in ("pledge_label", "pledge_command_argument")]
)
EXCEPTION_FIELDS = ["source_file", "source_row", "gp_raw", "reason"]


def read_cell(cell, name, kind):
    value = cell.text_content().strip()
    if name == "pledge_path":
        links = cell.xpath(".//a/@href")
        if len(links) > 1:
            raise ValueError("Multiple pledge links")
        return links[0] if links else None
    if not value:
        return None
    if pa.types.is_integer(kind):
        return int(value)
    if pa.types.is_floating(kind):
        return float(value)
    if pa.types.is_boolean(kind):
        return {"YES": True, "NO": False}[value.upper()]
    return value


def read_export(entry):
    content = (RAW / entry["source_file"]).read_bytes()
    verify(content, entry["sha256"], entry["bytes"])
    table = html.fragment_fromstring(content.decode("utf-8-sig").strip())
    headers = [" ".join(th.text_content().split()) for th in table.xpath(".//th")]
    if table.tag != "table" or headers != list(COLUMNS):
        raise ValueError(f"Unexpected table headers: {headers}")
    rows = []
    for position, tr in enumerate(table.xpath(".//tr[not(th)]"), start=1):
        cells = tr.xpath("./td")
        if len(cells) != len(headers):
            raise ValueError(f"Row {position} contains {len(cells)} cells")
        row = {key: entry[key] for key in ("source_file", "district_raw", "samiti_raw")}
        for cell, (name, kind) in zip(cells, COLUMNS.values(), strict=True):
            try:
                row[name] = read_cell(cell, name, kind)
            except (ValueError, KeyError) as exc:
                raise ValueError(f"Row {position}, {name}: {exc}") from exc
        pledge = cells[headers.index("View Pledge")]
        row["pledge_label"] = pledge.text_content().strip()
        anchors = pledge.xpath(".//a")
        row["pledge_command_argument"] = (
            anchors[0].get("commandargument") if anchors else None
        )
        if row["source_row"] != position or not row["gp_raw"] or not row["winner_name"]:
            raise ValueError(
                f"Missing seat, winner, or unexpected SN at row {position}"
            )
        rows.append(row)
    return rows


def exceptions(rows):
    counts = Counter((r["district_raw"], r["samiti_raw"], r["gp_raw"]) for r in rows)
    for row in rows:
        reasons = []
        if counts[row["district_raw"], row["samiti_raw"], row["gp_raw"]] > 1:
            reasons.append("repeated_seat_name")
        if row["winner_name"] == row["runner_up_name"]:
            reasons.append("same_printed_name")
        winner, runner = row["winner_votes"], row["runner_up_votes"]
        if winner is not None and runner is not None and winner < runner:
            reasons.append("winner_below_runner_up")
        for reason in reasons:
            yield {**{key: row[key] for key in EXCEPTION_FIELDS[:-1]}, "reason": reason}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", help="Preview one saved export")
    parser.add_argument("--preview-csv", type=Path, help="Destination for the preview")
    args = parser.parse_args()
    if bool(args.file) != bool(args.preview_csv):
        parser.error("--file and --preview-csv must be supplied together")
    with run_log("parse", COLLECTION) as event:
        records = inventory()
        selected = [records[args.file]] if args.file else records.values()
        rows = []
        failed = 0
        for entry in selected:
            try:
                if entry["download_status"] != "downloaded":
                    raise ValueError("Download unresolved")
                result = read_export(entry)
                entry.update(parse_status="parsed", winner_rows=len(result))
                rows.extend(result)
                event(
                    "parsed", source_file=entry["source_file"], winner_rows=len(result)
                )
            except (ValueError, OSError) as exc:
                entry.update(parse_status="error", winner_rows="")
                failed += 1
                event(
                    "parse_failed",
                    logging.ERROR,
                    source_file=entry["source_file"],
                    error=repr(exc),
                )
            checkpoint(records)
        if failed:
            raise SystemExit(f"{failed} unresolved exports; see events.jsonl")
        if args.file:
            save_csv(args.preview_csv, rows, SCHEMA.names)
            return
        destination = RELEASE / "2026" / "sarpanch_winners.parquet"
        destination.parent.mkdir(exist_ok=True)
        table = pa.Table.from_pylist(rows, schema=SCHEMA).replace_schema_metadata(
            {"collection": COLLECTION.name, "status": "provisional"}
        )
        partial = destination.with_suffix(".parquet.part")
        pq.write_table(table, partial)
        if not pq.read_table(partial).equals(table, check_metadata=True):
            raise ValueError("Saved table differs from parsed rows")
        save_csv(COLLECTION / "exceptions.csv", exceptions(rows), EXCEPTION_FIELDS)
        partial.replace(destination)
        event("saved", path=str(destination), rows=len(rows))


if __name__ == "__main__":
    main()
