# Rajasthan election data

For election tables, open [release/](release/). The [table inventory](../README.md#data) gives the year, row count, and unit of each published table. The [release manifest](MANIFEST.json) records columns and checksums.

| Collection | Inputs and audit records | Tables |
| --- | --- | --- |
| Historical sarpanch elections | [Source documents](raw/sarpanch/), [manual records](manual/sarpanch/) | [2005](release/2005/), [2010](release/2010/), [2015](release/2015/), [2020](release/2020/) |
| Block and district councils | [Panchayat Samiti books](raw/panchayat_samiti/), [Zila Parishad books](raw/zila_parishad/), [extracted pages](extracted/) | [2005](release/2005/) and [2010](release/2010/) |
| SEC website, 2020–2022 | [Four saved exports](raw/sec_scrape/), [conversion record](build/scrape_conversion.json) | [Multi-year tables and column definitions](release/README.md) |
| Panchayats linked across years | [Reviewed seat pairs](manual/crosswalks/), [geography references](reference/geography/) | [Linkage tables](release/linkage/) |
| 2026 sarpanch winners | [ChunavData collection, file receipts, and coverage](collections/chunavdata_sarpanch_2026/) | [Sarpanch winners](release/2026/sarpanch_winners.parquet) |
| 2026 block and district councils | [Party exports, ward pages, and receipts](collections/chunavdata_councils_2026/) | [Ward results and party counts](release/2026/) |

The [historical fetch log](raw/fetch_log.csv) records the provenance of files in [raw/](raw/), including the retained municipal and urban expansion documents.
