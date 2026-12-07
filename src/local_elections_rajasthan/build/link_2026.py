"""Link GP offices across the Rajasthan district reorganization."""

import pandas as pd

from local_elections_rajasthan.build.block_review_2026 import block_routes, keys
from local_elections_rajasthan.build.common import jaro_distance
from local_elections_rajasthan.paths import MANUAL, table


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
    routes = block_routes(left, right)
    routes = routes.loc[
        routes.same_block_name | routes.lgd_block_code.notna() | routes.evidence.notna()
    ].copy()
    routes["link_basis"] = "exact GP in blocks sharing a reviewed LGD identifier"
    routes.loc[routes.same_block_name, "link_basis"] = (
        "exact block and GP within reviewed district pair"
    )
    routes.loc[routes.evidence.notna(), "link_basis"] = (
        "exact GP within documented Beawar block pair"
    )
    matches = (
        right.rename(columns={"block": "block_2026"})
        .merge(
            routes[
                [
                    "district_2026",
                    "block_2026",
                    "district_2020",
                    "block_2020",
                    "link_basis",
                ]
            ]
        )
        .merge(left.rename(columns={"block": "block_2020"}))
        .dropna(subset=["gp"])
    )
    ids = ["source_id_2020", "source_id_2026"]
    manual = pd.read_csv(MANUAL / "crosswalks/beawar_amarpura_review.csv")
    resolved = manual[ids].merge(matches, on=ids, validate="one_to_one")
    if len(resolved) != len(manual):
        raise ValueError("Manual GP review no longer matches source records")
    resolved["link_basis"] = "Beawar Gazette and dated LGD GP identifier"
    available = matches.loc[
        ~matches[ids[0]].isin(manual[ids[0]]) & ~matches[ids[1]].isin(manual[ids[1]])
    ]
    unique = ~available.duplicated(ids[0], keep=False) & ~available.duplicated(
        ids[1], keep=False
    )
    links = pd.concat([available.loc[unique], resolved], ignore_index=True)
    links = links.loc[links.gp.ne("")].copy()

    # Compare the whole candidate graph, including already linked offices.
    # A competing exact office must still be able to veto a spelling match.
    def spelling_key(names):
        return names.str.replace(r"([aeiou])\1+", r"\1", regex=True).str.replace(
            r"(?<=[a-z])[ -]+(?=[a-z])", "", regex=True
        )

    old_names = left.rename(columns={"block": "block_2020", "gp": "gp_2020"})
    new_names = right.rename(columns={"block": "block_2026", "gp": "gp_2026"})
    old_names["spelling"] = spelling_key(old_names.gp_2020)
    new_names["spelling"] = spelling_key(new_names.gp_2026)
    pairs = (
        new_names.merge(
            routes[["district_2026", "block_2026", "district_2020", "block_2020"]]
        )
        .merge(old_names)
        .dropna(subset=["spelling"])
    )
    unique = ~pairs.duplicated(ids[0], keep=False) & ~pairs.duplicated(
        ids[1], keep=False
    )
    variants = pairs.loc[
        unique
        & pairs.spelling.ne("")
        & pairs.gp_2020.ne(pairs.gp_2026)
        & ~pairs.gp_2020.str.contains(r"\d")
        & ~pairs.gp_2026.str.contains(r"\d")
        & ~pairs[ids[0]].isin(links[ids[0]])
        & ~pairs[ids[1]].isin(links[ids[1]])
    ].copy()
    variants["link_basis"] = "unique GP spelling variant within eligible block pair"
    variants["gp"] = variants.gp_2026
    links["gp_2020"] = links.gp
    links["gp_2026"] = links.gp
    links = pd.concat([links, variants.drop(columns="spelling")], ignore_index=True)
    assert all(links[c].is_unique for c in ids)
    links["block"] = links.block_2026
    links["name_score"] = [
        1.0 - jaro_distance(a, b)
        for a, b in zip(links.gp_2020, links.gp_2026, strict=True)
    ]
    links.sort_values(ids).to_parquet(table("sarpanch_links_2020_2026"), index=False)


if __name__ == "__main__":
    main()
