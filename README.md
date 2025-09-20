PV Plant Performance Analysis
Overview

This project analyzes daily performance of a photovoltaic (PV) plant using Performance Ratio (PR) and Global Horizontal Irradiance (GHI) data. The goal is to merge raw CSV files into a single dataset and generate a visualization of performance trends.

PR (Performance Ratio): Indicates daily efficiency; higher values = better performance.

GHI (Global Horizontal Irradiance): Measures daily solar irradiation; higher values = sunnier days.

Dataset Structure

The dataset contains two folders: PR and GHI, organized by year-month:

dataset/
├─ PR/
│  ├─ 2019-07/
│  │  ├─ 2019-07-01_PR.csv
│  ├─ ...
├─ GHI/
│  ├─ 2019-07/
│  │  ├─ 2019-07-01_GHI.csv
│  ├─ ...

Project Files

main.py – Python script that:
Merges PR and GHI CSV files into one CSV.
Calculates dynamic budget line per fiscal year.
Visualizes PR trends with scatter points, 30-day moving average, budget line, and stats box.
Supports optional start_date and end_date for filtering.

merged_pr_ghi.csv – Combined CSV of all PR and GHI data (982 rows).

output.png – Graph showing:
Scatter points colored by GHI: <2=navy, 2–4=lightblue, 4–6=orange, >6=brown
Red line = 30-day moving average of PR
Green line = dynamic budget PR line
Stats box = average PR over last 7, 30, 60, 90, 365 days and lifetime
Count/percentage of points above budget PR

README.md – Project documentation.

How to Run

Install Python 3.x packages:
pip install pandas matplotlib


Update dataset path in main.py:
dataset_dir = r"C:\path\to\dataset"


Run the script:
python main.py


Outputs:
merged_pr_ghi.csv – Processed CSV
output.png – Graph
Console preview of merged data

Notes
Budget line decreases by 0.8 per fiscal year (July–June).
Scatter points are color-coded based on GHI.
Filter graph by start_date and end_date.

Author

Ch. Sai Rukvith
B.Tech CSE (Data Science), Nalla Narasimha Reddy College
Email: sairukvith1804@gmail.com
