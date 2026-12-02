# Rajasthan block and district councils, October–November 2026

The [2026 tables](../../release/2026/) use ChunavData's November 20 snapshot of the provisional results. The [raw files](raw/) comprise eight archived SEC party reports, 37 ChunavData district pages, and the statewide page. [files.csv](files.csv) identifies the URL, retrieval time, size, and checksum of each. The eight reports were checked against the [archive index](../chunavdata_sarpanch_2026/raw/documents.json). The HTML pages are ChunavData publications. The checksums of the pages record the bytes this repository received. [events.jsonl](events.jsonl) records collection and parsing runs.

[ChunavData district results index](https://chunavdata.com/rajasthan/panchayat-elections/2026/results) · [ChunavData export catalog](https://chunavdata.com/documents/rajasthan-sec-portal-exports)

## Coverage

The 37 district pages report 7,520 block council wards and 1,271 district council wards. The statewide page names two additional unopposed block members, in Karauli and Baran. Their body IDs, seat totals, and reservation labels were unavailable on that page and are null. The same snapshot reports that counting in Kota, Baran, Sri Ganganagar, and Karauli was deferred until December 17. No ward winners have been imputed from a party total.

The source also lists 14,199 sarpanch winners separately. The [village collection](../chunavdata_sarpanch_2026/) reads those from the more detailed block exports. The one urban September party report in the archive index belongs to a different election. The complete index is retained.

## Reproduce this collection

From the repository root:

```sh
uv run --frozen --with lxml==6.2.1 python scripts/panchayat_2026/download_councils.py
uv run --frozen --with lxml==6.2.1 python scripts/panchayat_2026/parse_councils.py
```

The downloader uses the saved November 20 archive index for the party exports and the saved statewide results page to enumerate the districts. The parser reads the collection offline, checks hashes and row counts and writes four tables. [Keys, fields, and joins](../../release/2026/README.md)
