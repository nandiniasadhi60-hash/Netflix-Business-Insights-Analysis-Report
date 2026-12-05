
import polars as pl
import matplotlib.pyplot as plt
from pathlib import Path

# Step 1: Define project paths
BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "dataset" / "netflix_cleaned.csv"
OUTPUT_FILE = BASE_DIR / "outputs" / "content_type_chart.png"


def analyze_content():

    print("\nNETFLIX CONTENT TYPE ANALYSIS")
    print("=" * 45)

    try:
        # Step 2: Load cleaned dataset
        df = pl.read_csv(INPUT_FILE)

        print("\nDataset loaded successfully!")
        print("Total records:", df.height)

        # Step 3: Calculate Movies and TV Shows
        content_counts = (
            df.group_by("type")
            .agg(
                pl.len().alias("total_titles")
            )
            .sort("total_titles", descending=True)
        )

        print("\nContent Distribution:")
        print(content_counts)

        # Step 4: Calculate percentages
        total = content_counts["total_titles"].sum()

        print("\nContent Percentages:")

        for row in content_counts.iter_rows(named=True):
            percentage = (row["total_titles"] / total) * 100
            print(
                f'{row["type"]}: '
                f'{row["total_titles"]} titles '
                f'({percentage:.2f}%)'
            )

        # Step 5: Prepare chart data
        labels = content_counts["type"].to_list()
        values = content_counts["total_titles"].to_list()

        # Step 6: Create output folder
        OUTPUT_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Step 7: Create bar chart
        plt.figure(figsize=(9, 6))

        bars = plt.bar(
            labels,
            values,
            color=["skyblue", "orange"]
        )

        plt.title("Netflix Movies vs TV Shows Analysis")
        plt.xlabel("Content Type")
        plt.ylabel("Number of Titles")
        plt.grid(axis="y", linestyle="--", alpha=0.4)

        # Display values on bars
        for bar in bars:
            height = bar.get_height()

            plt.text(
                bar.get_x() + bar.get_width() / 2,
                height,
                str(int(height)),
                ha="center",
                va="bottom"
            )

        plt.tight_layout()

        # Step 8: Save chart
        plt.savefig(OUTPUT_FILE, dpi=300)

        print("\nChart created successfully!")
        print("Saved at:", OUTPUT_FILE)

        plt.show()

    except FileNotFoundError:
        print("\nError: netflix_cleaned.csv not found!")
        print("Please run clean_data.py first.")

    except Exception as error:
        print("\nAn error occurred:", error)


# Main program
if __name__ == "__main__":
    analyze_content()
