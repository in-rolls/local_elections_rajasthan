"""Link GP offices across the Rajasthan district reorganization."""

import pandas as pd

from local_elections_rajasthan.paths import MANUAL, table


def keys(frame, gp, year):
    def clean(column):
        return (
            frame[column].str.lower().str.strip().str.replace(r"\s+", " ", regex=True)
        )

    return pd.DataFrame(
        {
            f"district_{year}": clean("district_raw"),
            "block": clean("samiti_raw").str.removesuffix(" panchayat samiti"),
            "gp": clean(gp),
        }
    )


def main():
    old = pd.read_parquet(table("sarpanch_winner_events_2020"))
    new = pd.read_parquet(table("sarpanch_winners_2026"))
    left = keys(old, "gram_panchayat", 2020).assign(source_id_2020=old.source_id)
    right = keys(new, "gp_raw", 2026).assign(
        source_id_2026=new.source_file + ":" + new.source_row.astype(str)
    )
    parents = pd.read_csv(MANUAL / "crosswalks/districts_2020_2026.csv")
    for frame, year in [(left, 2020), (right, 2026)]:
        district = f"district_{year}"
        if set(frame[district]) != set(parents[district]):
            raise ValueError(f"District crosswalk differs from {year} returns")
        if not frame[f"source_id_{year}"].is_unique:
            raise ValueError(f"Repeated source locator in {year}")
    if parents.duplicated(["district_2020", "district_2026"]).any():
        raise ValueError("Repeated district pair")
    matches = right.merge(parents).merge(left).dropna(subset=["gp", "block"])
    ids = ["source_id_2020", "source_id_2026"]
    unique = ~matches.duplicated(ids[0], keep=False) & ~matches.duplicated(
        ids[1], keep=False
    )
    links = matches.loc[
        unique & matches.gp.ne("") & matches.block.ne(""),
        ids + ["district_2020", "district_2026", "block", "gp"],
    ].copy()
    links["link_basis"] = "exact block and GP within reviewed district pair"
    links["name_score"] = 1.0
    links.sort_values(ids).to_parquet(table("sarpanch_links_2020_2026"), index=False)


if __name__ == "__main__":
    main()
