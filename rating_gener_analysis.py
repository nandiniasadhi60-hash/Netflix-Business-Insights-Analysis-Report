
import polars as pl
import matplotlib.pyplot as plt
from pathlib import Path

# =====================================
# 1. PROJECT PATHS
# =====================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "output" / "netflix_cleaned.csv"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

# =====================================
# 2. LOAD DATASET
# =====================================

print("Loading Netflix dataset...")

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Dataset not found: {INPUT_FILE}\n"
        "Please place netflix_cleaned.csv inside the output folder."
    )

df = pl.read_csv(INPUT_FILE)

print("Dataset loaded successfully!")
print(f"Total records: {df.height}")

# Check required columns
required_columns = ["rating", "listed_in"]

for column in required_columns:
    if column not in df.columns:
        raise ValueError(f"Missing required column: {column}")

# =====================================
# 3. CONTENT RATING ANALYSIS
# =====================================

print("\nGenerating content rating chart...")

rating_data = (
    df.filter(
        pl.col("rating").is_not_null()
        & (pl.col("rating").str.strip_chars() != "")
    )
    .group_by("rating")
    .agg(pl.len().alias("count"))
    .sort("count", descending=True)
)

ratings = rating_data["rating"].to_list()
rating_counts = rating_data["count"].to_list()

if not ratings:
    raise ValueError("No valid content rating data found.")

plt.figure(figsize=(12, 6))

bars = plt.bar(
    ratings,
    rating_counts,
    color="skyblue",
    edgecolor="black"
)

for bar in bars:
    height = bar.get_height()
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        height,
        str(int(height)),
        ha="center",
        va="bottom",
        fontsize=8
    )

plt.title("Netflix Content Rating Distribution")
plt.xlabel("Content Rating")
plt.ylabel("Number of Titles")
plt.xticks(rotation=45, ha="right")
plt.grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()

rating_path = OUTPUT_DIR / "rating_chart.png"
plt.savefig(rating_path, dpi=300, bbox_inches="tight")
plt.close()

print(f"Rating chart saved: {rating_path}")

# =====================================
# 4. GENRE ANALYSIS
# =====================================

print("\nGenerating genre chart...")

genre_data = (
    df.filter(
        pl.col("listed_in").is_not_null()
        & (pl.col("listed_in").str.strip_chars() != "")
    )
    .with_columns(
        pl.col("listed_in").str.split(",")
    )
    .explode("listed_in")
    .with_columns(
        pl.col("listed_in").str.strip_chars()
    )
    .filter(pl.col("listed_in") != "")
    .group_by("listed_in")
    .agg(pl.len().alias("count"))
    .sort("count", descending=True)
    .head(10)
)

genres = genre_data["listed_in"].to_list()
genre_counts = genre_data["count"].to_list()

if not genres:
    raise ValueError("No valid genre data found.")

plt.figure(figsize=(12, 7))

bars = plt.barh(
    genres[::-1],
    genre_counts[::-1],
    color="lightgreen",
    edgecolor="black"
)

for bar in bars:
    width = bar.get_width()
    plt.text(
        width + 2,
        bar.get_y() + bar.get_height() / 2,
        str(int(width)),
        va="center",
        fontsize=9
    )

plt.title("Top 10 Netflix Genres")
plt.xlabel("Number of Titles")
plt.ylabel("Genres")
plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()

genre_path = OUTPUT_DIR / "genre_chart.png"
plt.savefig(genre_path, dpi=300, bbox_inches="tight")
plt.close()

print(f"Genre chart saved: {genre_path}")

# =====================================
# 5. FINAL OUTPUT
# =====================================

print("\n=====================================")
print("NETFLIX RATING & GENRE ANALYSIS")
print("=====================================")

print("\nTop 5 Content Ratings:")

print(rating_data.head(5))

print("\nTop 5 Genres:")

print(genre_data.head(5))

print("\nProject completed successfully!")
print("Generated files:")
print("1. output/rating_chart.png")
print("2. output/genre_chart.png")
