"""Inventory Rajasthan block pairs for manual review, without assigning GP links."""

import pandas as pd

from local_elections_rajasthan.paths import BUILD, GEOGRAPHY, MANUAL, table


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


def block_routes(old, new):
    manual = MANUAL / "crosswalks"
    parents = pd.read_csv(manual / "districts_2020_2026.csv")
    district_pairs = parents[["district_2020", "district_2026"]]
    old = old.rename(columns={"block": "block_2020"})
    new = new.rename(columns={"block": "block_2026"})
    old_block = ["district_2020", "block_2020"]
    new_block = ["district_2026", "block_2026"]
    pair = new_block + old_block
    counts = new.groupby(new_block).size().rename("reported_offices").reset_index()

    # A statewide homonym cannot supply independent evidence for a predecessor.
    def distinct_gp(frame):
        return frame.loc[
            frame.gp.notna() & frame.gp.ne("") & ~frame.gp.duplicated(False)
        ]

    shared = distinct_gp(old).merge(distinct_gp(new), on="gp", validate="one_to_one")
    shared = shared.merge(district_pairs, validate="many_to_one")
    evidence = (
        shared.groupby(pair)
        .gp.agg(unique_gp_names="size", example_gps=lambda x: " | ".join(sorted(x)[:5]))
        .reset_index()
    )
    same = (
        new[new_block]
        .drop_duplicates()
        .merge(district_pairs)
        .merge(
            old[old_block].drop_duplicates(),
            left_on=["district_2020", "block_2026"],
            right_on=old_block,
        )[pair]
    )
    same["same_block_name"] = True
    aliases = pd.read_csv(GEOGRAPHY / "raj_samiti_xwalk.csv").dropna(
        subset=["lgd_block_code", "elex_district", "elex_samiti"]
    )
    aliases["district_2020"] = aliases.elex_district.str.strip().str.lower()
    aliases["label"] = aliases.elex_samiti.str.strip().str.lower()
    aliases = aliases[["district_2020", "label", "lgd_block_code"]].drop_duplicates()
    aliases = aliases.loc[~aliases.duplicated(["district_2020", "label"], keep=False)]
    old_alias = (
        old[old_block]
        .drop_duplicates()
        .merge(aliases.rename(columns={"label": "block_2020"}))
    )
    new_alias = (
        counts[new_block]
        .merge(district_pairs)
        .merge(aliases.rename(columns={"label": "block_2026"}))
    )
    lgd = new_alias.merge(old_alias)[[*pair, "lgd_block_code"]]
    reviewed = pd.read_csv(manual / "beawar_blocks_2020_2026.csv")
    routes = (
        same.merge(lgd, on=pair, how="outer")
        .merge(evidence, on=pair, how="outer")
        .merge(reviewed, on=pair, how="outer")
    )
    review = counts.merge(routes, on=new_block, how="left", validate="one_to_many")
    review["unique_gp_names"] = review.unique_gp_names.fillna(0).astype(int)
    review["same_block_name"] = review.same_block_name.eq(True)
    review["status"] = "no candidate"
    review.loc[review.block_2020.notna(), "status"] = "candidate for review"
    review.loc[review.evidence.notna(), "status"] = "reviewed"
    assert len(review[new_block].drop_duplicates()) == len(counts)
    assert counts.reported_offices.sum() == len(new)
    assert not review.duplicated(pair).any()
    return review


def main():
    old = keys(
        pd.read_parquet(table("sarpanch_winner_events_2020")), "gram_panchayat", 2020
    )
    new = keys(pd.read_parquet(table("sarpanch_winners_2026")), "gp_raw", 2026)
    review = block_routes(old, new)
    new_block = ["district_2026", "block_2026"]
    out = BUILD / "block_review_2026"
    out.mkdir(parents=True, exist_ok=True)
    review.sort_values(
        [*new_block, "unique_gp_names"], ascending=[True, True, False]
    ).to_csv(out / "block_candidates.csv", index=False)
    summary = (
        review.groupby(new_block)
        .agg(
            offices=("reported_offices", "first"),
            candidate_routes=("block_2020", "count"),
            reviewed_routes=("evidence", "count"),
            same_name_routes=("same_block_name", "sum"),
            unique_gp_names=("unique_gp_names", "sum"),
        )
        .reset_index()
    )
    summary.to_csv(out / "blocks.csv", index=False)
    print(
        summary.groupby("district_2026").offices.sum().sum(),
        "offices in",
        len(summary),
        "blocks",
    )
    print("Blocks without a candidate:", sum(summary.candidate_routes == 0))


if __name__ == "__main__":
    main()
