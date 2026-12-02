# Rajasthan rural election results, 2026

This release preserves provisional results obtained through ChunavData. Each Parquet file names its source collection in its metadata. The [manifest](../../MANIFEST.json) records that collection, publication status, schema, row count and file checksum.

| Table | One row per | Key |
| --- | --- | --- |
| [sarpanch_winners](sarpanch_winners.parquet) | Gram panchayat winner printed in a block export | `source_file, source_row` |
| [council_bodies](council_bodies.parquet) | Block or district council appearing in the ward results | `body_key` |
| [council_ward_results](council_ward_results.parquet) | Reported council ward result | `body_key, ward` |
| [council_party_report_rows](council_party_report_rows.parquet) | Source row describing the geography and denominator of a party report | `source_file, source_row` |
| [council_party_counts](council_party_counts.parquet) | Party or NOTA entry in a party-report row, including printed zeros | `source_file, source_row, party_code` |

**Village elections.** The [source dictionary and coverage notes](../../collections/chunavdata_sarpanch_2026/) describe all 17 printed columns, pledge links, source geography, and the 204-seat difference from the election announcement. The vote columns describe winners and runners-up. The full field of candidates cannot be reconstructed from them.

**Council wards.** Join wards to bodies on `body_key` to obtain office, district, printed council name, numeric portal ID where supplied, total seats, declared seats, and source page. The key combines office, district, and body name within this snapshot. Each ward row retains its ward number, printed reservation, winner and runner-up names, parties, votes, printed margin, and whether the page marked the winner unopposed. A dash in a numeric field becomes null. `source_row` counts from one within the body's table, or within the statewide list for the two deferred-district winners.

**Party reports.** Join counts to report rows on both `source_file` and `source_row`. Each row records the office, measure (votes received or seats won), geographic scope (body, district, or state) and all available printed identifiers, serial numbers, seat and body counts, and reported total. `source_row` starts at one after the header. The same figure can appear at multiple levels or in separate reports. Select one report and one scope before summing. State totals from two different reports remain separately attributable to each file.

For example, Ajmer Rural's block council has 19 declared wards. In the body-level seat report, INC has 11 and BJP has 8. The separate vote report records 33,203 for INC, 26,263 for BJP, and 1,112 for NOTA. Across all 456 bodies in the 37-district reports, party counts independently match the parties of the 8,791 named ward winners. The two other named unopposed winners fall outside those reports. [Source files and retrieval records](../../collections/chunavdata_councils_2026/)

To check the release against the saved sources without downloading anything, run the following from the repository root. The verifier compares the village cells using Python's standard HTML reader and checks the ward winners against the independently published party totals.

```sh
uv run --frozen --with lxml==6.2.1 python scripts/panchayat_2026/verify_results.py
```
