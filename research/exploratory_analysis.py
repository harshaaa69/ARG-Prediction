from pathlib import Path
import json
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

ROOT_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = ROOT_DIR / "datasets" / "card_ontology" / "aro.tsv"
REPORT_DIR = ROOT_DIR / "reports" / "eda"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATASET_PATH, sep="\t")

description_lengths = df["Description"].str.len()
name_lengths = df["Name"].str.len()

fig, ax = plt.subplots(figsize=(10, 6))
ax.hist(description_lengths, bins=40, color="#0D9488", edgecolor="white")
ax.set_title("Ontology Description Length Distribution")
ax.set_xlabel("Number of Characters")
ax.set_ylabel("Frequency")
fig.tight_layout()
fig.savefig(REPORT_DIR / "description_length_distribution.png", dpi=200)
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 6))
ax.hist(name_lengths, bins=30, color="#2563EB", edgecolor="white")
ax.set_title("Ontology Name Length Distribution")
ax.set_xlabel("Number of Characters")
ax.set_ylabel("Frequency")
fig.tight_layout()
fig.savefig(REPORT_DIR / "name_length_distribution.png", dpi=200)
plt.close(fig)

unique_counts = df.nunique()

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.bar(unique_counts.index.tolist(), unique_counts.to_numpy(dtype=int), color="#7C3AED")
ax.bar_label(bars)
ax.set_title("Unique Values by Dataset Attribute")
ax.set_ylabel("Unique Values")
ax.tick_params(axis="x", rotation=15)
fig.tight_layout()
fig.savefig(REPORT_DIR / "unique_values.png", dpi=200)
plt.close(fig)

summary = {
    "total_records": int(len(df)),
    "description_length": {
        "minimum": int(description_lengths.min()),
        "maximum": int(description_lengths.max()),
        "mean": round(float(description_lengths.mean()), 2),
        "median": float(description_lengths.median())
    },
    "name_length": {
        "minimum": int(name_lengths.min()),
        "maximum": int(name_lengths.max()),
        "mean": round(float(name_lengths.mean()), 2),
        "median": float(name_lengths.median())
    },
    "unique_descriptions": int(df["Description"].nunique()),
    "repeated_description_occurrences": int(
        len(df) - df["Description"].nunique()
    )
}

with (REPORT_DIR / "eda_summary.json").open("w", encoding="utf-8") as file:
    json.dump(summary, file, indent=4)

print(json.dumps(summary, indent=4))
print(f"\nEDA reports saved to: {REPORT_DIR}")