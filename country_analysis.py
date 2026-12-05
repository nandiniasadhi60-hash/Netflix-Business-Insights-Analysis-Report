
import polars as pl
import matplotlib.pyplot as plt
from pathlib import Path

# =====================================
# 1. PROJECT FILE PATHS
# =====================================

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "data" / "netflix_titles.csv"
OUTPUT_DIR = BASE_DIR / "output"

# Create output folder automatically
OUTPUT_DIR.mkdir(exist_ok=True)

# =====================================
# 2. LOAD NETFLIX DATASET
# =====================================

print("Loading Netflix dataset...")

if not DATA_FILE.exists():
    raise FileNotFoundError(
        f"Dataset not found: {DATA_FILE}"
    )

df = pl.read_csv(
    DATA_FILE,
    infer_schema_length=10000,
    encoding="utf8-lossy"
)

print("Dataset loaded successfully!")
print("Total records:", df.height)

# =====================================
# 3. CHECK REQUIRED COLUMNS
# =====================================

required_columns = ["type", "country"]

for column in required_columns:
    if column not in df.columns:
        raise ValueError(
            f"Required column missing: {column}"
        )

# =====================================
# 4. HANDLE MISSING COUNTRY VALUES
# =====================================

df = df.filter(
    pl.col("country").is_not_null()
)

# =====================================
# 5. SPLIT MULTIPLE COUNTRIES
# =====================================

country_df = (
    df.with_columns(
        pl.col("country").str.split(",")
    )
    .explode("country")
    .with_columns(
        pl.col("country").str.strip_chars()
    )
    .filter(
        pl.col("country") != ""
    )
)

# =====================================
# 6. COUNTRY-WISE CONTENT ANALYSIS
# =====================================

country_analysis = (
    country_df
    .group_by("country")
    .agg([
        pl.len().alias("total_titles"),

        (pl.col("type") == "Movie")
        .sum()
        .alias("total_movies"),

        (pl.col("type") == "TV Show")
        .sum()
        .alias("total_tv_shows")
    ])
    .sort(
        "total_titles",
        descending=True
    )
)

print("\nCOUNTRY-WISE NETFLIX ANALYSIS")
print(country_analysis)

# =====================================
# 7. SAVE COUNTRY ANALYSIS CSV
# =====================================

csv_file = OUTPUT_DIR / "country_analysis.csv"

country_analysis.write_csv(csv_file)

print("\nCountry analysis CSV saved successfully!")

# =====================================
# 8. SELECT TOP 10 COUNTRIES
# =====================================

top_countries = country_analysis.head(10)

countries = top_countries["country"].to_list()

counts = top_countries["total_titles"].to_list()

# =====================================
# 9. CREATE BAR CHART
# =====================================

plt.figure(figsize=(12, 6))

plt.bar(countries, counts)

plt.title(
    "Top 10 Countries with Netflix Content",
    fontsize=15
)

plt.xlabel("Countries")
plt.ylabel("Total Netflix Titles")

plt.xticks(
    rotation=45,
    ha="right"
)

plt.tight_layout()

# =====================================
# 10. SAVE CHART IMAGE
# =====================================

chart_file = OUTPUT_DIR / "country_chart.png"

plt.savefig(
    chart_file,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# =====================================
# 11. FINAL MESSAGE
# =====================================

print("\nProject completed successfully!")

print("CSV File:", csv_file)
print("Chart File:", chart_file)
