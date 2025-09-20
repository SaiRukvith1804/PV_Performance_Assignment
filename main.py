import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.lines import Line2D

# ==============================
# STEP 1: Data Processing
# ==============================
def load_and_merge_data(base_dir, start_date=None, end_date=None):
    """
    Reads PR and GHI CSV files from nested directories, merges them into a single DataFrame.
    Filters by optional start_date and end_date.
    Returns a DataFrame with columns: Date, GHI, PR
    """
    records = []

    # Loop over both parameters
    for param in ["PR", "GHI"]:
        param_dir = os.path.join(base_dir, param)
        if not os.path.exists(param_dir):
            print(f"Warning: {param_dir} does not exist")
            continue

        # Walk through all subdirectories
        for root, _, files in os.walk(param_dir):
            for f in files:
                if f.endswith(".csv"):
                    file_path = os.path.join(root, f)
                    try:
                        df_tmp = pd.read_csv(file_path)
                        for _, row in df_tmp.iterrows():
                            date_val = row['Date']
                            # Use column if present, else fallback
                            value = row[param] if param in df_tmp.columns else row.iloc[1]
                            records.append({"Date": date_val, "Param": param, "Value": float(value)})
                    except Exception as e:
                        print(f"Skipping file {file_path}, error: {e}")

    if not records:
        print("No data collected")
        return pd.DataFrame()

    # Convert to DataFrame and pivot
    df = pd.DataFrame(records)
    df_wide = df.pivot(index="Date", columns="Param", values="Value").reset_index()

    # Convert Date to datetime
    df_wide["Date"] = pd.to_datetime(df_wide["Date"], format="%Y-%m-%d", errors="coerce")
    df_wide = df_wide.dropna(subset=["Date", "PR", "GHI"])
    df_wide = df_wide.sort_values("Date")

    # Apply date filtering if specified
    if start_date:
        df_wide = df_wide[df_wide["Date"] >= pd.to_datetime(start_date)]
    if end_date:
        df_wide = df_wide[df_wide["Date"] <= pd.to_datetime(end_date)]

    return df_wide

# ==============================
# STEP 2: Budget Line Calculation
# ==============================
def create_budget_line(dates, start_value=73.9, yearly_drop=0.8):
    """
    Generates the budget line for PR over time.
    Drops by yearly_drop per fiscal year (July–June)
    """
    def fiscal_year(d):
        return d.year if d.month >= 7 else d.year - 1

    fy_start = fiscal_year(dates.min())
    budget = []
    for d in dates:
        years_passed = fiscal_year(d) - fy_start
        budget.append(start_value - yearly_drop * years_passed)
    return budget

# ==============================
# STEP 3: Visualization
# ==============================
def plot_pr(df, save_path="output.png"):
    """
    Creates the PR visualization with:
    - Scatter points colored by GHI
    - 30-day moving average (red line)
    - Budget line (green line)
    - Stats box with averages
    """
    if df.empty:
        print("DataFrame is empty. Cannot plot.")
        return

    df["PR_MA30"] = df["PR"].rolling(window=30).mean()
    df["Budget_PR"] = create_budget_line(df["Date"])

    # Color mapping based on GHI
    def map_color(ghi):
        if ghi < 2: return "navy"
        elif ghi < 4: return "lightblue"
        elif ghi < 6: return "orange"
        else: return "brown"

    colors = df["GHI"].apply(map_color)

    fig, ax = plt.subplots(figsize=(14, 6))

    # Scatter points
    ax.scatter(df["Date"], df["PR"], c=colors, s=20, alpha=0.7)
    # 30-day moving average
    ax.plot(df["Date"], df["PR_MA30"], color="red", linewidth=2, label="30-day MA PR")
    # Budget line
    ax.plot(df["Date"], df["Budget_PR"], color="green", linewidth=2, label="Budget PR")

    # Axis formatting
    ax.set_xlabel("Date")
    ax.set_ylabel("Performance Ratio [%]")
    ax.set_title(f"Performance Ratio Evolution\nFrom {df['Date'].min().date()} to {df['Date'].max().date()}")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    plt.xticks(rotation=45)

    # Legend for GHI bins
    legend_elements = [
        Line2D([0], [0], marker='o', color='w', label='< 2', markerfacecolor='navy', markersize=8),
        Line2D([0], [0], marker='o', color='w', label='2-4', markerfacecolor='lightblue', markersize=8),
        Line2D([0], [0], marker='o', color='w', label='4-6', markerfacecolor='orange', markersize=8),
        Line2D([0], [0], marker='o', color='w', label='> 6', markerfacecolor='brown', markersize=8),
    ]
    ax.legend(handles=legend_elements + ax.get_lines(), loc="upper right")

    # Points above budget
    above = (df["PR"] > df["Budget_PR"]).sum()
    total = df["PR"].count()
    percentage = 100 * above / total
    ax.text(0.01, 0.92, f"Points above Budget PR = {above}/{total} ({percentage:.1f}%)",
            transform=ax.transAxes, fontsize=10,
            bbox=dict(facecolor="white", alpha=0.7, edgecolor="gray"))

    # Stats box
    stats = []
    for window in [7, 30, 60, 90, 365]:
        if len(df) >= window:
            avg = df["PR"].tail(window).mean()
            stats.append(f"Avg PR last {window}-d: {avg:.1f}%")
    stats.append(f"Lifetime Avg PR: {df['PR'].mean():.1f}%")
    ax.text(0.98, 0.25, "\n".join(stats), transform=ax.transAxes,
            ha="right", fontsize=10, bbox=dict(facecolor="white", alpha=0.7, edgecolor="gray"))

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.show()
    print(f"Graph saved as {save_path}")

# ==============================
# STEP 4: Main Execution
# ==============================
if __name__ == "__main__":
    dataset_dir = r"C:\Users\sairu\Downloads\python vscodes\projectrukvith\dataset"

    df = load_and_merge_data(dataset_dir, start_date="2019-07-01", end_date="2022-03-24")

    if not df.empty:
        df.to_csv("merged_pr_ghi.csv", index=False)
        print("Merged CSV saved as merged_pr_ghi.csv")
        plot_pr(df, save_path="output.png")
