import os
import datetime
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

def analyze_groups(csv_path, value_col, group_col, make_plot=True):
    """
    Reads a CSV, extracts Group 1 & 2 based on group_col,
    performs a two-tailed Welch t-test, prints stats,
    computes a 95% CI, and optionally plots a boxplot.

    Parameters
    ----------
    csv_path : str
        Path to the CSV file.
    value_col : str
        Column containing numeric values.
    group_col : str
        Column containing group labels (1 or 2).
    make_plot : bool
        If True, generates a boxplot.
    """

    # ---- LOAD DATA ----
    df = pd.read_csv(csv_path)

    # ---- VALIDATION ----
    for col in (value_col, group_col):
        if col not in df.columns:
            raise ValueError(f"Column '{col}' not found. Available: {list(df.columns)}")

    # ---- MAP AND SPLIT GROUPS ----
    # Map condition codes so that '2' and '3' are combined, and '4N' and '5N' are combined.
    # This creates two comparison groups: '2/3' and '4N/5N'. Any other codes are ignored.
    mapped = df[group_col].astype(str).str.strip()
    mapping = {
        '2': '2/3', '3': '2/3',
        '4N': '4N/5N', '5N': '4N/5N'
    }
    df['_group_mapped'] = mapped.replace(mapping)

    # Internal mapped keys (these match the values created by `mapping` above).
    mapped_key1 = '2/3'
    mapped_key2 = '4N/5N'

    # Display labels for the plot and printed output (user-facing names)
    group1_label = 'Hypoxia'
    group2_label = 'Normoxia'

    # Select data using the internal mapped keys, but display the nicer labels above
    group1 = df[df['_group_mapped'] == mapped_key1][value_col].dropna()
    group2 = df[df['_group_mapped'] == mapped_key2][value_col].dropna()

    # ---- BASIC STATS ----
    n1, n2 = len(group1), len(group2)
    mean1, mean2 = group1.mean(), group2.mean()
    std1, std2 = group1.std(), group2.std()

    # ---- TWO-TAILED T-TEST (Welch) ----
    t_stat, p_value = stats.ttest_ind(group1, group2, equal_var=False)

    # ---- 95% CONFIDENCE INTERVAL ----
    diff = mean1 - mean2
    se = np.sqrt(std1**2/n1 + std2**2/n2)

    df_welch = (std1**2/n1 + std2**2/n2)**2 / (
        (std1**2/n1)**2/(n1-1) + (std2**2/n2)**2/(n2-1)
    )

    t_crit = stats.t.ppf(1 - 0.025, df_welch)
    ci_lower = diff - t_crit * se
    ci_upper = diff + t_crit * se

    # ---- PRINT RESULTS ----
    print("\n===== GROUP STATISTICS =====")
    print(f"{group1_label}: n={n1}, mean={mean1:.4f}, std={std1:.4f}")
    print(f"{group2_label}: n={n2}, mean={mean2:.4f}, std={std2:.4f}")

    print("\n===== TWO-TAILED T-TEST (Welch) =====")
    print(f"t-statistic: {t_stat:.4f}")
    print(f"p-value: {p_value:.6f}")
    print(f"Degrees of freedom (Welch): {df_welch:.4f}")

    print("\n===== 95% CONFIDENCE INTERVAL (Group1 - Group2) =====")
    print(f"Difference in means: {diff:.4f}")
    print(f"95% CI: [{ci_lower:.4f}, {ci_upper:.4f}]")

    # ---- PLOT ----
    # ---- PLOT ----
    plot_path = None
    if make_plot:
        if n1 == 0 or n2 == 0:
            print("Insufficient data to create plot (one or both groups empty). Skipping plot.")
        else:
            # Use a clean style and create a high-resolution figure
            plt.style.use('seaborn-whitegrid')
            fig, ax = plt.subplots(figsize=(8, 6))

            positions = [1, 2]

            # Boxplot with colored boxes (patch_artist=True required)
            box = ax.boxplot(
                [group1, group2],
                positions=positions,
                labels=[group1_label, group2_label],
                patch_artist=True,
                medianprops=dict(color='black', linewidth=1.5),
                boxprops=dict(linewidth=1.2),
                whiskerprops=dict(linewidth=1.0),
                capprops=dict(linewidth=1.0),
                flierprops=dict(marker='o', markerfacecolor='gray', markersize=4, alpha=0.6)
            )

            # Apply a pleasing color palette to the boxes
            colors = ['#4C72B0', '#DD8452']
            for patch, color in zip(box['boxes'], colors):
                patch.set_facecolor(color)
                patch.set_alpha(0.75)

            # Overlay the individual points with slight horizontal jitter
            rng = np.random.default_rng(seed=42)
            jitter_strength = 0.08
            x1 = rng.normal(positions[0], jitter_strength, size=len(group1))
            x2 = rng.normal(positions[1], jitter_strength, size=len(group2))

            ax.scatter(x1, group1, color='white', edgecolor='black', zorder=10, s=36, alpha=0.9, linewidth=0.5)
            ax.scatter(x2, group2, color='white', edgecolor='black', zorder=10, s=36, alpha=0.9, linewidth=0.5)

            # Mark the means with a distinctive marker
            ax.scatter(positions[0], mean1, color='black', marker='D', s=64, zorder=12, label='Mean')
            ax.scatter(positions[1], mean2, color='black', marker='D', s=64, zorder=12)

            # Annotate test statistics and CI in the top-left corner of the axes
            stats_text = (
                f"t = {t_stat:.3f}, p = {p_value:.3g}\n"
                f"Δ = {diff:.3f} (95% CI: {ci_lower:.3f}, {ci_upper:.3f})\n"
                f"n = {n1}, {n2}"
            )
            ax.text(
                0.02,
                0.98,
                stats_text,
                transform=ax.transAxes,
                fontsize=10,
                verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='white', alpha=0.85, edgecolor='0.8')
            )

            ax.set_ylabel(value_col)
            ax.set_title(f"{value_col} by Group")
            ax.set_xticks(positions)
            ax.set_xticklabels([group1_label, group2_label])
            ax.grid(axis='y', alpha=0.25)
            plt.tight_layout()

            # Save with timestamp and high DPI
            timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            out_name = f"Boxplot_result_{timestamp}.png"
            plt.savefig(out_name, dpi=300, bbox_inches='tight')
            plt.close(fig)

            plot_path = os.path.abspath(out_name)

    # Return results for further use
    results = {
        "group1": group1,
        "group2": group2,
        "group1_label": group1_label,
        "group2_label": group2_label,
        "mean1": mean1,
        "mean2": mean2,
        "std1": std1,
        "std2": std2,
        "t_stat": t_stat,
        "p_value": p_value,
        "df_welch": df_welch,
        "diff": diff,
        "ci_lower": ci_lower,
        "ci_upper": ci_upper
    }

    # Add plot path if a plot was created
    if plot_path is not None:
        results['plot_path'] = plot_path

    return results

results = analyze_groups(
    csv_path="SummaryImage.csv",
    value_col="Count_Nuclei",
    group_col="Metadata_CondCode",
    make_plot=True
)