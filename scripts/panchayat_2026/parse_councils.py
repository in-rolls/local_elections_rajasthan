"""Read retained district ward pages and the eight rural party reports offline."""

import csv
import re

import pyarrow as pa
import pyarrow.parquet as pq
from archive import run_log, verify
from download_councils import COLLECTION, INDEX_PAGE, LEDGER, RAW
from lxml import html

from local_elections_rajasthan.paths import RELEASE

PARTIES = {"AAP", "BAP", "BJP", "BSP", "CPIM", "INC", "IND", "NPP", "RLP", "NOTA"}
WARD_HEADER = ["Ward", "Reservation", "Winner", "Party", "Votes", "Runner-up", "Margin"]


def number(value):
    return None if value == "—" else int(value.replace(",", ""))


def body_key(office, district, name):
    return f"{office}:{district}:{name}"


def read_wards(doc, filename, district, bodies, wards):
    for table in doc.xpath("//table[thead/tr/th[1]='Ward']"):
        if [c.text_content() for c in table.xpath("thead/tr/th")] != WARD_HEADER:
            raise ValueError(f"{filename}: ward headers changed")
        details = table.xpath("ancestor::details/summary")
        if details:
            office = "panchayat_samiti"
            name = details[0].text.strip()
            caption = details[0].xpath("span")[0].text_content()
        else:
            office = "zila_parishad"
            section = table.xpath("ancestor::section[1]")[0]
            name = section.xpath(".//h2")[0].text_content()
            identifier = (
                section.xpath("./p")[0].text_content().removeprefix("Local body ")
            )
            declared = section.xpath("./div/span")[0].text_content()
            caption = f"body {identifier} · {declared}"
        match = re.fullmatch(r"body (\d+) · (\d+) / (\d+)", caption)
        if not match:
            raise ValueError(f"{filename}: unexpected body caption {caption}")
        identifier, declared, seats = map(int, match.groups())
        key = body_key(office, district, name)
        bodies.append(
            dict(
                body_key=key,
                office=office,
                district=district,
                body_name=name,
                body_id=identifier,
                seats=seats,
                declared=declared,
                source_file=filename,
            )
        )
        trs = table.xpath("tbody/tr")
        if len(trs) != declared:
            raise ValueError(f"{key}: {len(trs)} ward rows for {declared} declarations")
        for position, tr in enumerate(trs, 1):
            ward, quota, winner, party, votes, runner, margin = [
                c.text_content().strip() for c in tr.xpath("./th|./td")
            ]
            runner_name = runner_party = runner_votes = None
            if runner != "—":
                match = re.fullmatch(r"(.*) \(([^,]+), ([\d,]+)\)", runner)
                if not match:
                    raise ValueError(
                        f"{key}, ward {ward}: unexpected runner-up {runner}"
                    )
                runner_name, runner_party, printed_votes = match.groups()
                runner_votes = number(printed_votes)
            wards.append(
                dict(
                    body_key=key,
                    ward=int(ward),
                    reserved_raw=quota,
                    winner_name=winner.removesuffix(" (unopposed)"),
                    winner_party=party,
                    winner_votes=number(votes),
                    unopposed=winner.endswith(" (unopposed)"),
                    runner_up_name=runner_name,
                    runner_up_party=runner_party,
                    runner_up_votes=runner_votes,
                    margin=number(margin),
                    source_row=position,
                )
            )


def read_deferred(doc, bodies, wards):
    items = doc.xpath("//section[@aria-labelledby='deferred-count']/ul/li")
    if len(items) != 2:
        raise ValueError("Deferred district list changed")
    for position, item in enumerate(items, 1):
        match = re.fullmatch(
            r"(.+?): (.+?), ward (\d+), (.+) \((.+), Un-Opposed Winner\)",
            item.text_content(),
        )
        if not match:
            raise ValueError(f"Unexpected deferred record: {item.text_content()}")
        district, name, ward, winner, party = match.groups()
        key = body_key("panchayat_samiti", district, name)
        bodies.append(
            dict(
                body_key=key,
                office="panchayat_samiti",
                district=district,
                body_name=name,
                body_id=None,
                seats=None,
                declared=None,
                source_file=INDEX_PAGE,
            )
        )
        wards.append(
            dict(
                body_key=key,
                ward=int(ward),
                reserved_raw=None,
                winner_name=winner,
                winner_party=party,
                winner_votes=None,
                unopposed=True,
                runner_up_name=None,
                runner_up_party=None,
                runner_up_votes=None,
                margin=None,
                source_row=position,
            )
        )


def read_party_report(doc, filename, summaries, counts):
    rows = doc.xpath("descendant-or-self::table//tr")
    headers = [" ".join(c.text_content().split()) for c in rows[0].xpath("th")]
    office = "panchayat_samiti" if "_CEP_" in filename else "zila_parishad"
    metric = "seats_won" if "winner" in filename.lower() else "votes_received"
    for position, tr in enumerate(rows[1:], 1):
        cells = [c.text_content().strip() for c in tr.xpath("th|td")]
        grand = cells[0] == "Grand Total"
        if grand:
            if tr.xpath("td")[0].get("colspan") != "2":
                raise ValueError(f"{filename}: unexpected total row layout")
            cells.insert(1, "")
        values = dict(zip(headers, cells, strict=True))
        parties = {k: int(values.pop(k)) for k in headers if k in PARTIES}
        if grand:
            # The body-name column in the footer gives the number of bodies.
            body_count = int(cells[2])
            for k in ("PS Name", "ZP Name"):
                values.pop(k, None)
        else:
            body_count = None
        scope = "district" if "_State_" in filename else "body"
        fields = dict(
            source_file=filename,
            source_row=position,
            office=office,
            measure=metric,
            scope="state" if grand else scope,
            district=None,
            body_name=None,
            district_id=None,
            body_id=None,
            printed_serial=None,
            body_count=body_count,
            seats=None,
            reported_total=None,
        )
        names = {
            "Sr No.": "printed_serial",
            "Name of District": "district",
            "DistrictNameEnglish": "district",
            "PS Name": "body_name",
            "ZP Name": "body_name",
            "LocalBodyName": "body_name",
            "DistrictID": "district_id",
            "LocalBodyID": "body_id",
            "Wards": "seats",
            "Total Constituency": "seats",
            "TOTAL": "reported_total",
            "Total PS": "body_count",
            "Total ZP": "body_count",
        }
        for header, value in values.items():
            field = names[header]
            if value not in ("", "Grand Total"):
                fields[field] = (
                    value if field in ("district", "body_name") else int(value)
                )
        summaries.append(fields)
        counts.extend(
            dict(
                source_file=filename, source_row=position, party_code=party, count=count
            )
            for party, count in parties.items()
        )


def unique(rows, fields):
    keys = {tuple(row[k] for k in fields) for row in rows}
    if len(keys) != len(rows):
        raise ValueError(f"Duplicate key {fields}")


def main():
    with run_log("parse_councils", COLLECTION) as event:
        bodies, wards, summaries, counts = [], [], [], []
        with LEDGER.open(newline="", encoding="utf-8") as stream:
            files = list(csv.DictReader(stream))
        if len(files) != 46:
            raise ValueError("Collection incomplete")
        for entry in files:
            filename = entry["source_file"]
            try:
                content = (RAW / filename).read_bytes()
                verify(content, entry["sha256"], int(entry["bytes"]))
                doc = html.fromstring(content.decode("utf-8-sig"))
                if filename == INDEX_PAGE:
                    read_deferred(doc, bodies, wards)
                elif entry["report"] == "district_page":
                    read_wards(doc, filename, entry["district"], bodies, wards)
                else:
                    read_party_report(doc, filename, summaries, counts)
                event("parsed", source_file=filename)
            except Exception as exc:
                raise ValueError(f"{filename}: {exc}") from exc
        unique(bodies, ["body_key"])
        unique(wards, ["body_key", "ward"])
        unique(summaries, ["source_file", "source_row"])
        unique(counts, ["source_file", "source_row", "party_code"])
        if (len(bodies), len(wards)) != (458, 8793):
            raise ValueError(
                f"Unexpected coverage: {len(bodies)} bodies, {len(wards)} wards"
            )
        destination = RELEASE / "2026"
        destination.mkdir(exist_ok=True)
        for name, rows in (
            ("council_bodies", bodies),
            ("council_ward_results", wards),
            ("council_party_report_rows", summaries),
            ("council_party_counts", counts),
        ):
            table = pa.Table.from_pylist(rows).replace_schema_metadata(
                {"collection": COLLECTION.name, "status": "provisional"}
            )
            partial = destination / f"{name}.parquet.part"
            pq.write_table(table, partial)
            if not pq.read_table(partial).equals(table, check_metadata=True):
                raise ValueError(f"{name}: Parquet round trip failed")
            partial.replace(destination / f"{name}.parquet")
            event("saved", table=name, rows=len(rows))


if __name__ == "__main__":
    main()
