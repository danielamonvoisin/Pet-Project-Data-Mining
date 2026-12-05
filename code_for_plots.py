"""Generate the two figures for the football prediction project."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

OUTCOMES = ["home_win", "draw", "away_win"]
CLUBS = ["Real Madrid", "Espanyol", "FC Barcelona", "Atlético de Madrid"]
ADJUSTED_IDS = [12, 17, 28, 29, 31, 39]


def calculate_scores(matches):
    # The actual outcome is 1 and the other two outcomes are 0.
    result_index = matches["result_90min"].map({"1": 0, "X": 1, "2": 2})
    if result_index.isna().any():
        raise ValueError("Every match must have a result of 1, X, or 2.")
    actual = np.eye(3)[result_index.to_numpy()]

    probabilities = {}
    for stage in ("before", "after"):
        columns = [f"{stage}_{outcome}_pct" for outcome in OUTCOMES]
        values = matches[columns].to_numpy(dtype=float) / 100
        if not (np.all((0 <= values) & (values <= 1))
                and np.allclose(values.sum(axis=1), 1)):
            raise ValueError(f"{stage.upper()} probabilities must sum to 100%.")
        probabilities[stage] = values

    odds = matches[[f"odds_{outcome}" for outcome in OUTCOMES]].to_numpy(dtype=float)
    if not np.all(np.isfinite(odds) & (odds > 1)):
        raise ValueError("Decimal odds must be finite and greater than 1.")
    implied = 1 / odds
    market = implied / implied.sum(axis=1, keepdims=True)
    probabilities["market"] = market

    # Brier sums the three squared errors for each match.
    scores = matches[["match_id"]].copy()
    for stage, values in probabilities.items():
        scores[stage] = ((values - actual) ** 2).sum(axis=1)
    scores["adjusted"] = scores["match_id"].isin(ADJUSTED_IDS)
    return scores, market


def compare_clubs(matches, market):
    # One row per club appearance. Matches with two selected clubs count for both.
    home = pd.DataFrame({
        "club": matches["home_team"],
        "gap": matches["before_home_win_pct"] - 100 * market[:, 0],
    })
    away = pd.DataFrame({
        "club": matches["away_team"],
        "gap": matches["before_away_win_pct"] - 100 * market[:, 2],
    })
    gaps = pd.concat([home, away], ignore_index=True)
    return gaps[gaps["club"].isin(CLUBS)]


def plot_club_gaps(gaps, output):
    # PS02: compare distributions across groups with a horizontal boxplot.
    # PS06: group by club and display its count, median, and mean.
    summary = gaps.groupby("club")["gap"].agg(["count", "median", "mean"]).loc[CLUBS]
    print("\nBEFORE minus market win probability (percentage points)")
    print(summary.round(2).to_string())

    fig, ax = plt.subplots(figsize=(7.1, 4.1), layout="constrained")
    sns.boxplot(data=gaps, x="gap", y="club", order=CLUBS,
                color="#a8d1d8", width=0.52, showfliers=False, ax=ax)
    sns.stripplot(data=gaps, x="gap", y="club", order=CLUBS, jitter=False,
                  color="#155b6a", alpha=0.62, size=4, ax=ax)
    ax.scatter(summary["mean"], range(len(CLUBS)), marker="D", s=40,
               color="#a94b2c", label="Mean", zorder=5)
    ax.axvline(0, color="#475569", linestyle="--", linewidth=1)
    ax.set_yticks(range(len(CLUBS)),
                  [f"{club} (n={summary.loc[club, 'count']})" for club in CLUBS])
    ax.set(title="Initial win probabilities compared with the market",
           xlabel="BEFORE minus market (percentage points)",
           ylabel="")
    ax.legend(frameon=False, loc="lower left")
    fig.savefig(output / "team_preference_boxplot.png", dpi=250)
    plt.close(fig)


def plot_forecast_errors(scores, output):
    # PS07: use a scatter plot and a category to distinguish groups.
    # PS09: summarize forecast error with RMSE as well as mean Brier.
    averages = scores[["before", "after", "market"]].mean()
    summary = pd.DataFrame({"Mean Brier": averages, "RMSE": np.sqrt(averages / 3)})
    print(f"\nForecast errors (n={len(scores)})")
    print(summary.round(4).to_string())
    print("\nMean Brier for matches with an unadjusted AFTER entry")
    print(scores.loc[~scores["adjusted"], ["before", "after", "market"]]
          .mean().round(4).to_string())

    difference = scores["after"] - scores["before"]
    tied = np.isclose(difference, 0)
    improved = ((difference < 0) & ~tied).sum()
    worsened = ((difference > 0) & ~tied).sum()
    scores = scores.assign(entry_type=scores["adjusted"].map({
        True: "Adjusted AFTER entry", False: "Unadjusted AFTER entry"
    }))

    fig, ax = plt.subplots(figsize=(6, 5.2), layout="constrained")
    limit = scores[["before", "after"]].max().max() + 0.06
    ax.plot([0, limit], [0, limit], "--", color="#64748b", linewidth=1)
    sns.scatterplot(data=scores, x="before", y="after", hue="entry_type",
                    hue_order=["Unadjusted AFTER entry", "Adjusted AFTER entry"],
                    palette=["#156e79", "#a94b2c"], s=55, alpha=0.8, ax=ax)
    ax.set(xlim=(-0.03, limit), ylim=(-0.03, limit), aspect="equal",
           xlabel="BEFORE Brier score", ylabel="AFTER Brier score",
           title="How forecast errors changed after seeing the odds")
    ax.legend(title=None, frameon=False, loc="upper left")
    ax.text(0.98, 0.03, f"Better: {improved}   Same: {tied.sum()}   Worse: {worsened}",
            transform=ax.transAxes, ha="right", fontsize=9)
    fig.savefig(output / "before_after_brier_scatter.png", dpi=250)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("41_Match_Predictions.csv"))
    parser.add_argument("--output", type=Path, default=Path("figures"))
    args = parser.parse_args()
    matches = pd.read_csv(args.data)
    if matches.empty or not matches["match_id"].is_unique:
        raise ValueError("The dataset must contain matches with unique IDs.")
    args.output.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    scores, market = calculate_scores(matches)
    plot_club_gaps(compare_clubs(matches, market), args.output)
    plot_forecast_errors(scores, args.output)


if __name__ == "__main__":
    main()
