
import polars as pl
import matplotlib.pyplot as plt
from pathlib import Path

# Step 1: Define project paths
BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "dataset" / "netflix_cleaned.csv"
OUTPUT_FILE = BASE_DIR / "outputs" / "yearly_trend_chart.png"


def analyze_netflix_trends():

    print("\nNETFLIX TREND ANALYSIS BY RELEASE YEAR")
    print("=" * 50)

    try:
        # Step 2: Load cleaned dataset
        df = pl.read_csv(INPUT_FILE)

        print("\nDataset loaded successfully!")
        print("Total records:", df.height)

        # Step 3: Convert release_year into integer
        df = df.with_columns(
            pl.col("release_year").cast(
                pl.Int64, strict=False
            )
        )

        # Step 4: Remove missing release years
        df = df.filter(
            pl.col("release_year").is_not_null()
        )

        # Step 5: Calculate yearly content releases
        yearly_data = (
            df.group_by("release_year")
            .agg(
                pl.len().alias("total_titles")
            )
            .sort("release_year")
        )

        print("\nYearly Content Releases:")
        print(yearly_data)

        # Step 6: Calculate yearly growth and decline
        yearly_data = yearly_data.with_columns(
            pl.col("total_titles")
            .diff()
            .alias("change")
        )

        yearly_data = yearly_data.with_columns(
            (
                pl.col("change")
                / (pl.col("total_titles") - pl.col("change"))
                * 100
            ).alias("growth_percentage")
        )

        print("\nYearly Growth and Decline:")
        print(yearly_data)

        # Step 7: Identify highest release year
        highest_year = yearly_data.sort(
            "total_titles",
            descending=True
        ).row(0, named=True)

        print("\nHighest Content Release Year:")
        print("Year:", highest_year["release_year"])
        print("Total Titles:", highest_year["total_titles"])

        # Step 8: Prepare chart data
        years = yearly_data["release_year"].to_list()
        counts = yearly_data["total_titles"].to_list()

        # Step 9: Create outputs folder
        OUTPUT_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Step 10: Create line chart
        plt.figure(figsize=(12, 6))

        plt.plot(
            years,
            counts,
            marker="o",
            linewidth=2,
            label="Yearly Content Releases"
        )

        plt.title("Netflix Content Releases by Release Year")
        plt.xlabel("Release Year")
        plt.ylabel("Number of Titles")
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.legend()
        plt.tight_layout()

        # Step 11: Save chart
        plt.savefig(OUTPUT_FILE, dpi=300)

        print("\nTrend chart created successfully!")
        print("Saved at:", OUTPUT_FILE)

        plt.show()

    except FileNotFoundError:
        print("\nError: netflix_cleaned.csv not found!")
        print("Please run clean_data.py first.")

    except Exception as error:
        print("\nAn error occurred:", error)


# Main program
if __name__ == "__main__":
    analyze_netflix_trends()
