"""Collect rural council party reports and published ward-level result pages."""

import csv
import hashlib
import json
from urllib.parse import urljoin, urlparse

from archive import download, run_log, save_csv, verify
from download_sarpanch import INDEX, INDEX_HASH
from lxml import html

from local_elections_rajasthan.paths import DATA

COLLECTION = DATA / "collections" / "chunavdata_councils_2026"
RAW = COLLECTION / "raw"
LEDGER = COLLECTION / "files.csv"
RESULTS = "https://chunavdata.com/rajasthan/panchayat-elections/2026/results"
INDEX_PAGE = "state_results.html"


def district_pages():
    doc = html.parse(str(RAW / INDEX_PAGE), html.HTMLParser(encoding="utf-8"))
    links = doc.xpath("//table[.//th[normalize-space()='ZP declared']]//tbody//a")
    if len(links) != 37:
        raise ValueError(f"Expected 37 district links, found {len(links)}")
    for link in links:
        url = urljoin(RESULTS, link.get("href"))
        if not url.startswith(RESULTS + "/"):
            raise ValueError(f"Unexpected district link {url}")
        yield urlparse(url).path.rsplit("/", 1)[1] + ".html", url, link.text_content()


def main():
    with run_log("download_councils", COLLECTION) as event:
        RAW.mkdir(exist_ok=True)
        if LEDGER.exists():
            with LEDGER.open(encoding="utf-8", newline="") as stream:
                records = {row["source_file"]: row for row in csv.DictReader(stream)}
        else:
            records = {}

        def collect(name, url, kind, district="", digest=None, size=None):
            path = RAW / name
            if name in records and path.exists():
                receipt = records[name]
                verify(path.read_bytes(), receipt["sha256"], int(receipt["bytes"]))
                if digest:
                    verify(path.read_bytes(), digest, size)
                return
            fetched = download(url, path, digest, size, event)
            content = path.read_bytes()
            row = dict(
                source_file=name,
                report=kind,
                district=district,
                url=url,
                sha256=hashlib.sha256(content).hexdigest(),
                bytes=len(content),
                fetched_at_utc=fetched,
            )
            records[name] = row
            save_csv(LEDGER, records.values(), row.keys())

        index = INDEX.read_bytes()
        verify(index, INDEX_HASH)
        for doc in json.loads(index)["documents"]:
            if doc["collection"] == "portal-result-exports" and doc[
                "sourceUrl"
            ].endswith(("code=CEP", "code=CEZ")):
                collect(
                    doc["filenameOriginal"],
                    doc["fileUrl"],
                    "party_export",
                    digest=doc["sha256"],
                    size=doc["bytes"],
                )
        collect(INDEX_PAGE, RESULTS, "state_page")
        for name, url, district in district_pages():
            collect(name, url, "district_page", district)
        if len(records) != 46:
            raise ValueError(f"Expected 8 exports and 38 pages, found {len(records)}")


if __name__ == "__main__":
    main()
