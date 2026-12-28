# Rajasthan local-election data, 2005–2026

[![DOI](https://img.shields.io/badge/DOI-10.7910%2FDVN%2F6YPB5C-blue)](https://doi.org/10.7910/DVN/6YPB5C)

Seat reservations and election results for Rajasthan's rural local governments. The repository provides standardized Gram Panchayat records for 2005, 2010, 2015, and 2020; Panchayat Samiti and Zila Parishad member records for 2005 and 2010; and a separate collection from the commission's 2020–2022 results website. The [2026 release](data/release/2026/) adds provisional sarpanch and council results obtained from ChunavData. Source publications and extraction files are retained for offline reproduction.

## Data

The [data guide](data/README.md) maps collections to their source records and results. The published tables are under [`data/release/`](data/release/), in the folders of the in-rolls [layout standard](https://github.com/in-rolls/local_elections/blob/main/docs/layout.md): one folder per election, `linkage/` for GP links across elections, and the 2020–2022 website tables, which span several elections, directly in `release/`. [MANIFEST.json](data/MANIFEST.json) records each table's sha256, row count and columns.

<!-- datasets:start -->

| File | Rows | Each row represents |
| --- | ---: | --- |
| [2005/panchayat_samiti_results.parquet](data/release/2005/panchayat_samiti_results.parquet) | 5,257 | Panchayat Samiti member seat |
| [2005/sarpanch_results.parquet](data/release/2005/sarpanch_results.parquet) | 9,178 | Gram Panchayat seat |
| [2005/zila_parishad_results.parquet](data/release/2005/zila_parishad_results.parquet) | 1,008 | Zila Parishad member ward |
| [2010/panchayat_samiti_results.parquet](data/release/2010/panchayat_samiti_results.parquet) | 5,273 | Panchayat Samiti member ward |
| [2010/sarpanch_results.parquet](data/release/2010/sarpanch_results.parquet) | 9,166 | Gram Panchayat seat |
| [2010/zila_parishad_results.parquet](data/release/2010/zila_parishad_results.parquet) | 1,013 | Zila Parishad member ward |
| [2015/sarpanch_results.parquet](data/release/2015/sarpanch_results.parquet) | 9,862 | Gram Panchayat seat |
| [2020/sarpanch_candidate_events.parquet](data/release/2020/sarpanch_candidate_events.parquet) | 67,689 | Candidate in a 2020 general-election phase |
| [2020/sarpanch_reservations.parquet](data/release/2020/sarpanch_reservations.parquet) | 11,314 | Gram Panchayat reservation record |
| [2020/sarpanch_winner_events.parquet](data/release/2020/sarpanch_winner_events.parquet) | 11,300 | Winner in a 2020 general-election phase |
| [2026/council_bodies.parquet](data/release/2026/council_bodies.parquet) | 458 | Council with a reported ward result |
| [2026/council_party_counts.parquet](data/release/2026/council_party_counts.parquet) | 10,128 | Party or NOTA count in one party-report row |
| [2026/council_party_report_rows.parquet](data/release/2026/council_party_report_rows.parquet) | 1,066 | Party-report row, including totals |
| [2026/council_ward_results.parquet](data/release/2026/council_ward_results.parquet) | 8,793 | Reported council member ward |
| [2026/sarpanch_winners.parquet](data/release/2026/sarpanch_winners.parquet) | 14,199 | Printed Gram Panchayat winner |
| [linkage/gp_lgd_crosswalk.parquet](data/release/linkage/gp_lgd_crosswalk.parquet) | 6,473 | Accepted election match key to LGD GP link |
| [linkage/sarpanch_2005_2010.parquet](data/release/linkage/sarpanch_2005_2010.parquet) | 8,320 | Unambiguous GP link between 2005 and 2010 |
| [linkage/sarpanch_2005_2020.parquet](data/release/linkage/sarpanch_2005_2020.parquet) | 6,024 | Unambiguous GP link across all four years |
| [linkage/sarpanch_2010_2015.parquet](data/release/linkage/sarpanch_2010_2015.parquet) | 7,899 | Unambiguous GP link between 2010 and 2015 |
| [linkage/sarpanch_2015_2020.parquet](data/release/linkage/sarpanch_2015_2020.parquet) | 8,291 | Unambiguous GP link between 2015 and 2020 |
| [linkage/sarpanch_2020_2026.parquet](data/release/linkage/sarpanch_2020_2026.parquet) | 4,088 | One-to-one GP office link between 2020 and 2026 |
| [linkage/sarpanch_lgd.parquet](data/release/linkage/sarpanch_lgd.parquet) | 24,465 | Sarpanch source record with an LGD GP code |
| [nomination_stats.parquet](data/release/nomination_stats.parquet) | 13,473 | Gram Panchayat nomination-statistics record |
| [sarpanch_candidates.parquet](data/release/sarpanch_candidates.parquet) | 68,202 | Contesting Sarpanch candidate |
| [sarpanch_source_records.parquet](data/release/sarpanch_source_records.parquet) | 39,520 | Source record with reviewed geography and identity |
| [sarpanch_winners.parquet](data/release/sarpanch_winners.parquet) | 11,432 | Sarpanch winner record |
| [ward_member_winners.parquet](data/release/ward_member_winners.parquet) | 110,296 | Ward-winning Panch record |

<!-- datasets:end -->

The 2020–2026 links pair Gram Panchayat offices across elections. The `link_basis` column distinguishes exact block and GP name matches from links based on reviewed block pairs, spelling variants or a documented manual review. A link does not establish that the boundaries stayed the same.

The separate website collection is available as Parquet in `data/release/` (`sarpanch_candidates`, `sarpanch_winners`, `ward_member_winners`, `nomination_stats`; their row IDs in the 2020 event tables read `sarpanch_candidates:<row>` and `sarpanch_winners:<row>`). Its [conversion record](data/build/scrape_conversion.json) gives source and output hashes. The DOI [10.7910/DVN/6YPB5C](https://doi.org/10.7910/DVN/6YPB5C) identifies this deposited 2020–2022 collection, not the subsequently added 2005–2020 standardized files.

The 2026 edition attributes the archived exports to the Rajasthan State Election Commission and the captured results pages to ChunavData. No separate redistribution license was identified for the captured pages. The repository’s code license and the prior Dataverse deposit’s CC0 designation apply to their respective materials.

The original four `*.csv.gz` files are in [`data/raw/sec_scrape/`](data/raw/sec_scrape/). The spelling `WarnWinningPanch` is the original filename. All cells, repeated rows, and empty strings are retained in these four Parquet exports; numeric-looking values remain strings.

## Columns

The four standardized Gram Panchayat files share this dictionary:

| Column | Meaning |
| --- | --- |
| `year` | Election or reservation-roster year |
| `district_raw`, `samiti_raw`, `gp_raw` | Source geographic labels, trimmed and uppercased |
| `gp_std` | Lowercase, transliterated Gram Panchayat label with punctuation removed; not a stable geographic identifier |
| `winner_name` | Source winner name; null throughout the 2020 reservation roster |
| `winner_woman` | Winner-sex coding; null throughout 2020; 2015 is manually coded from names |
| `reserved_woman` | Whether the seat is reserved for women, parsed from the reservation label |
| `reserved_caste` | Rajasthan's seat categories: `GEN`, `SC`, `ST`, or `OBC` |
| `reserved_raw` | Original reservation label |

Winner characteristics and seat reservations describe different attributes. Women can win unreserved seats. `GEN` means unreserved and `OBC` denotes Other Backward Classes; downstream datasets may use different labels.

Member-seat files have additional source, vote, party, ward, and validation fields. Their complete dictionaries document all recodes and exceptions:

- Panchayat Samiti: [2005](data/release/2005/panchayat_samiti_results_dictionary.md), [2010](data/release/2010/panchayat_samiti_results_dictionary.md).
- Zila Parishad: [2005](data/release/2005/zila_parishad_results_dictionary.md), [2010](data/release/2010/zila_parishad_results_dictionary.md).
- Website collection: [column definitions](data/release/README.md) and [exact column lists](data/build/scrape_conversion.json).

## Coverage and known gaps

The Gram Panchayat files contain changing rosters across years. They do not provide stable identifiers or a validated cross-year seat linkage. The 2020 standardized file is a reservation roster: **all 11,314 winner names and winner-sex values are missing**. The separate 11,432-row website winner file spans multiple election periods and is not automatically joined to that roster.

Missing source sex and reservation labels remain missing in the standardized files; they are not coded as male or unreserved.

The cross-year links are research links between printed names, recorded pair by pair in `data/manual/crosswalks/`. They are not official identifiers and do not establish that a panchayat's boundaries are unchanged.

The 2015 source omits winner sex. Its published coding was inferred from candidate names and manually reviewed; it is not a source-reported demographic field. Municipal publications and the 2015/2020 Panchayat Samiti and Zila Parishad books are held under `data/raw/` but are outside the standardized member-seat exports.

The member-seat parsers check printed statewide and body totals, retain vacant seats, and preserve raw values beside documented corrections. The 2005 Panchayat Samiti roster has one reservation-total disagreement and one filled seat with a blank winner name. Its ward numbers are inferred from source order. Both Zila Parishad books print Churu's 27 wards as 5–31; the files retain those printed values and provide an explicitly documented 1–27 sequence. See the dictionaries before using corrected or inferred fields.

Earlier project notes reported spreadsheet-altered copies of the ward-winner file, including names such as `6-00` changed to times and `SEP 2021` changed to `Sep-21`. Use the original compressed file or its verified Parquet export here. Those external copies are not used to build these exports.

## How collected

| Collection | Source and method | Reproduction |
| --- | --- | --- |
| Gram Panchayat 2005/2010/2015/2020 | Saved Rajasthan source tables, with separate manual winner-sex coding for 2015 | `src/local_elections_rajasthan/build/standardize_sources.py` |
| Panchayat Samiti and Zila Parishad 2005/2010 | Rajasthan SEC PDF result books; extract positioned words, then parse the saved extraction | `make data` |
| Website 2020–2022 | [Rajasthan SEC Gram Panchayat results page](https://sec.rajasthan.gov.in/grampanchayatdetails.aspx), collected with Scrapy | Offline conversion of the four saved CSVs |

The original website collector and download/upload notebooks are available at [commit 1177de8](https://github.com/in-rolls/local_elections_rajasthan/tree/1177de86e7e2f106c4556eef6b98d3c75d2ba4b2/scripts). The maintained tools process saved sources.

## Usage

```bash
git clone https://github.com/in-rolls/local_elections_rajasthan.git
cd local_elections_rajasthan
uv sync --frozen --group dev
make verify
```

```python
import pyarrow.parquet as pq

seats = pq.read_table("data/release/2015/sarpanch_results.parquet")
print(seats.select(["district_raw", "gp_raw", "reserved_woman"]))
```

`make data` rebuilds all published outputs from saved sources using Python:

| Stage | Command | Inputs and outputs |
| --- | --- | --- |
| Extract result books | `make extract` | PDFs under `data/raw/panchayat_samiti/` and `data/raw/zila_parishad/` → positioned words in `data/extracted/*_pages.jsonl` |
| Parse result books | `make parse` | Saved page extractions → four member-seat Parquets |
| Convert website exports | `make scrape` | Four original `data/raw/sec_scrape/*.csv.gz` files → `data/release/` |
| Standardize GP records | `make sources` | Saved GP tables → `data/release/<year>/sarpanch_results.parquet` (2020: `sarpanch_reservations`) |
| Build election histories | `make elections` | Standardized records and website exports → `data/release/2020/`, `data/release/linkage/` and `sarpanch_source_records`, refreshed metadata and README inventory |

The GP inputs under `data/raw/sarpanch/` are `sarpanch_2005.csv`, `sarpanch_2010.csv`, `sarpanch_2015_manual_sex.csv`, and `sarpanch_2020_clean.csv`. The 2015 winner-sex coding is manual; the 2020 reservation roster supplies no winner attributes.

Extraction retains word coordinates without interpreting table columns. The 2010 Zila Parishad extraction also retains fonts so the parser can exclude the watermark layer. Parsing checks seat keys, serial or ward sequences, and printed reservation and winner totals. Aggregate controls are not added as seat observations; the member-seat dictionaries document retained contradictions.

To reprocess one result book:

```bash
uv run python -m local_elections_rajasthan.parse.result_books.extract --book panchayat_samiti_2010
uv run python -m local_elections_rajasthan.parse.result_books.panchayat_samiti_2010
```

The extractor accepts `--source` and `--output`; the parser accepts `--input` and `--output`.

To regenerate only the website exports into a separate directory:

```bash
uv run python -m local_elections_rajasthan.parse.scrape.convert --out /tmp/scrape_check
```

The website converter checks the expected headers defined in its Python module, rejects malformed or empty files, and preserves every source cell as text. Add `--check` to compare the saved exports, schemas and source hashes without rewriting them.

## Election histories and geographic links

The source records, 2020 candidate and winner events, GP panels and LGD crosswalk are listed in the inventory above.

### Seat crosswalks

`data/manual/crosswalks/sarpanch_2005_2010.csv`, `sarpanch_2010_2015.csv` and `sarpanch_2015_2020.csv` are the record of which seat in one election is which seat in the next. Each row is one candidate pair: the `source_id`, printed district, samiti and gram panchayat of both seats, a `decision` (`accept` or `reject`) and its `basis`.

| `basis` | Meaning | 2005–2010 | 2010–2015 | 2015–2020 |
| --- | --- | ---: | ---: | ---: |
| `reviewed_same_name` | Reviewed and accepted; the standardized names agree | 7,600 | 6,657 | 5,847 |
| `reviewed_variant` | Reviewed and accepted; the names differ in spelling | 690 | 512 | 1,596 |
| `same_standardized_name` | Not reviewed; reviewed district and samiti labels and the standardized panchayat name agree, and neither seat has a reviewed accepted pair | 106 | 760 | 886 |
| `reviewed_rejected` | Reviewed and rejected | 1,570 | 509 | 4,705 |

`review_distance` is the reviewer's own class for how far apart the two names are (0 is the same name). The reviewed rows come from the link files of the `quota` study, which this repository no longer carries separately; a pair that study both accepted and rejected is recorded as rejected.

The panels read only these files. A seat accepted into more than one pair is ambiguous, and all its pairs are dropped: 8,320 of 8,396 accepted pairs remain for 2005–2010, 7,899 of 7,929 for 2010–2015 and 8,291 of 8,329 for 2015–2020. The four-wave panel chains the three. Each two-wave panel carries the pair's `link_basis` and `name_score`, the Jaro-Winkler similarity of the two printed panchayat names. `match_key` is the standardized name of the latest wave in a panel. The build fails if a crosswalk's printed names no longer equal the source records its `source_id` values point at.

The four panels retain the existing reservation, caste-category, winner, district/samiti, and history columns. `count_treated`, `never_treated`, and `always_treated` in the four-wave panel describe **2005, 2010, and 2015**, excluding 2020. `source_id_YYYY` links each panel wave back to the original attributes in `source_records.parquet`. Source identities combine the source-file name and its one-based row number before filtering; they are stable within the pinned source edition. They do not identify a person across different editions.

Event identities include election type, phase, and reviewed district/samiti/GP labels. Candidate serial, name, and parent/spouse name determine candidate-key ambiguity. Winner sex is joined only through a unique candidate name within the same event. The files retain uniqueness flags, original source-row numbers, reservation-source comparisons, and missing values. Contact columns are omitted. Exact duplicate records are collapsed before identity checks; the retained `source_id` refers to the first source row.

The GP crosswalk links each 2010 panchayat name to one LGD panchayat. First it takes the same normalized name in the panchayat's reviewed LGD block (`exact`). For the rest it takes either the mutually nearest name in that block at Jaro-Winkler distance at most 0.20, where neither side has a tie (`fuzzy`), or the same name, found once, in another LGD block of the same election district, for panchayats whose block was reorganized (`exact_other_block`). A panchayat with both kinds of evidence is left unlinked, as is an LGD panchayat claimed twice. Names that both carry numbers, Devanagari numerals included, must carry the same ones. An independent matcher in `quota_spending`, built on the village-to-GP mapping and tehsil names, agrees with 98% of the same-block links it also makes and 70% of the other-block links; in the other-block disagreements inspected, the exact name here was the better link. The crosswalk is built on the 2005–2010 panel and keyed by the panchayat's 2010 name; it is not a complete statewide LGD crosswalk. `sarpanch_lgd.parquet` gives the code of each source record: `lgd_basis` is `own_name` where the record's standardized name is that 2010 name, and `linked_seat` where the seat crosswalks tie it to such a record. Linked records that reach two codes get none. Join it to a panel on `source_id_YYYY`; a `match_key` join misses a panchayat whose spelling changed. Studies attach their own Census/SHRUG covariates and outcomes.

`data/reference/geography/` contains the exact LGD GP directory, 2024 village-to-GP mapping, and reviewed district/samiti/block crosswalks used by the producer. Its `MANIFEST.json` records each file's original path, repository commit, and SHA-256. These are attributed reference snapshots; the LGD directory's original extraction is not reconstructed here. The `raj_block_xwalk.csv` is retained as a historical reviewed input; the active bridge uses `raj_samiti_xwalk.csv`.

```bash
make elections
make verify
```

`make elections` rebuilds events, histories, and geographic links, then refreshes metadata and the README inventory. `ELECTION_PRODUCTS_DIR` redirects election products to another directory. `make verify` rebuilds into a temporary directory and compares the published fields, types, and row order with the retained sources.

## Development

Maintained Python code lives under `src/local_elections_rajasthan/`: `parse/` reads saved result books and website exports; `build/` standardizes sources and constructs election histories and geographic links. No R runtime is needed.

`make data` rebuilds all published outputs from saved sources. `make check` runs Ruff and the full source-to-Parquet verification. `make data-summary` refreshes the inventory above. The result-book parsers retain their checks on seat keys, printed totals, vacancies and source contradictions.

## Citation

For the deposited website collection: Gaurav Sood and Suriyan Laohaprapanon (2023), *Gram Panchayat Election Data For Rajasthan (2020/2021/2022)*, Harvard Dataverse, version 1.0. [DOI](https://doi.org/10.7910/DVN/6YPB5C).

For the broader repository, also identify the commit and files used. [CITATION.cff](CITATION.cff) provides repository metadata and a separate reference for the deposited collection.

## License

Code is [MIT licensed](LICENSE). The deposited 2020–2022 collection is released under CC0 1.0, as recorded by Dataverse. That deposit's license does not establish a license for every other source publication held here.

## 🔗 Adjacent Repositories

- [in-rolls/local_elections_kerala](https://github.com/in-rolls/local_elections_kerala) — Kerala Local Government Seat Reservation Data and Winner Attributes
- [in-rolls/local_elections_delimitation_rajasthan](https://github.com/in-rolls/local_elections_delimitation_rajasthan) — Digitized Rajasthan GP Delimitation Files
- [in-rolls/local_elections_bihar](https://github.com/in-rolls/local_elections_bihar) — Bihar panchayat elections: 2016 candidates and votes for six offices; 2021 mukhiya candidates, results, winners and seat reservations
- [in-rolls/local_elections_uttarakhand](https://github.com/in-rolls/local_elections_uttarakhand) — Data on Local Elections from Uttarakhand
- [in-rolls/local_elections_up](https://github.com/in-rolls/local_elections_up) — UP Local Election Data --- GP and ULB. Seat reservation, winner, and candidates for some elections

✨ _Powered by [Adjacent](https://github.com/gojiplus/adjacent)_ 🚀

## Maintenance

This is a point-in-time data collection; see the [shared maintenance policy](https://github.com/soodoku/data-repos#maintenance-policy). Run the affected parsers on retained inputs when code changes and the relevant data validators when inputs or outputs change. Full-data checks and publication are explicit operations. Routine edits do not require hosted CI, Docker, a Python-version matrix, Preen or pre-commit.

## Year-first export

[The catalog](data/release/catalog.csv) lists one table per election year, office
and record type. The `path` is relative to the export. The `source_table` is
relative to this repository. See this repository's source descriptions for coverage.
[Other published tables](data/release/supplements.csv) remain available with
their checksums and reasons for separate treatment.

Run `make year-first OUT=/path/to/new-directory` with the national
`local_elections` package on the Python path. Use Python 3.12+ and the national
PyArrow pin (23.0.1). For a source checkout, set
`PYTHONPATH=/path/to/local_elections/src` before running Make.
The export runs offline and requires a new output directory.
The catalog's `where` column maps source fields to lists of accepted values.
Every source row must be selected exactly once within its table. Where the local
tier differs from the national code, `tier_source` retains the original value.
See the national repository's `docs/state_repositories.md` for the vocabulary.
