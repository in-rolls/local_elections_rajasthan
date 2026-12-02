# Rajasthan sarpanch winners, October–November 2026

The [winner table](../../release/2026/sarpanch_winners.parquet) contains 14,199 printed results in 453 block exports across 41 districts. ChunavData captured the provisional SEC reports on November 20. This repository retrieved the archive on December 2, 2026 UTC. The direct SEC collection can be compared with this snapshot when available.

[Archive catalog](https://chunavdata.com/documents/rajasthan-sec-portal-exports) · [SEC source page](https://sec.rajasthan.gov.in/GramPanchayatDetails.aspx)

## Coverage and audit records

- [raw/](raw/) holds the original JSON index and all 453 winner exports. Each XLS file is a UTF-8 HTML table. [files.csv](files.csv) records each filename, both retrieval times, archive URL, SHA-256, byte size, download outcome, parse outcome, and observed winner count. The JSON index also records the SEC URL and election-period selection.
- [events.jsonl](events.jsonl) records attempts, errors, and outcomes by run ID, including the initial 403. Rerunning the collector checks retained file hashes before attempting missing downloads.
- [exceptions.csv](exceptions.csv) points to six rows in which the runner-up has more votes and 32 rows where winner and runner-up have identical printed names. All are in the release. A shared name alone cannot identify an individual.
- ChunavData reports 14,403 gram panchayats in the announcement and empty exports for Lakheri, Deeg, Kumher, and Rajmathai HQ Falsund. None of these four blocks has a winner file in the archive index. The difference between the announced and observed counts is 204. The archive does not explain the status of each missing seat. [Coverage statement](https://chunavdata.com/rajasthan/panchayat-elections/2026/results/sarpanch)
- The archive lists no full contesting-candidate or ward-panch winner report for this election. Pledge links are preserved as supplied. The linked PDFs are outside the archived result exports.

## Reading the columns

The key is `(source_file, source_row)`, with `source_row` equal to the printed SN. District and samiti come from the export filename. The gram panchayat, reservation label, candidate count, unopposed indicator, elector count, polled/rejected/valid votes, poll percentage, winner and runner-up names and votes, NOTA votes, and tendered votes come from the corresponding source cells. NOTA is “None of the Above.” Vote counts and percentages are transcribed from the report. A printed zero remains zero, including for unopposed seats. A blank runner-up name becomes null.

The pledge column supplies the displayed label, link target, and command argument. In 402 rows the label is empty and the target is the directory `/Nominations/`. The raw HTML retains every attribute. The source row is sufficient to recover original formatting and capitalization. An independent HTML reader compared all 17 printed columns and both link attributes against every released row.

## Reproduce this collection

From the repository root:

```sh
uv run --frozen python scripts/panchayat_2026/download_sarpanch.py
uv run --frozen --with lxml==6.2.1 python scripts/panchayat_2026/parse_winners.py
```

The first command uses curl. The second reads saved files offline, checks their headers and serial numbers, and writes the Parquet table and exception list.
