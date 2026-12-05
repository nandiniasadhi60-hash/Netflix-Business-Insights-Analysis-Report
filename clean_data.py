
import polars as pl
from pathlib import Path

# Step 1: Define project paths
BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "dataset" / "netflix_titles.csv"
OUTPUT_FILE = BASE_DIR / "dataset" / "netflix_cleaned.csv"


def clean_netflix_data():

    print("\nNETFLIX DATA CLEANING PROJECT")
    print("=" * 45)

    try:
        # Step 2: Load original dataset
        df = pl.read_csv(
            INPUT_FILE,
            infer_schema_length=10000,
            null_values=["", "NULL", "null"]
        )

        print("\nOriginal dataset loaded successfully!")
        print("Original rows and columns:", df.shape)

        # Step 3: Remove duplicate records
        df = df.unique(
            subset=["show_id"],
            keep="first"
        )

        # Step 4: Handle missing values
        df = df.with_columns([
            pl.col("director").fill_null("Not Available"),
            pl.col("cast").fill_null("Not Available"),
            pl.col("country").fill_null("Not Available"),
            pl.col("rating").fill_null("Not Rated"),
            pl.col("date_added").fill_null("Not Available"),
            pl.col("duration").fill_null("Not Available"),
            pl.col("listed_in").fill_null("Not Available"),
            pl.col("description").fill_null("No Description")
        ])

        # Step 5: Remove extra spaces from text columns
        text_columns = [
            "type",
            "title",
            "director",
            "cast",
            "country",
            "rating",
            "duration",
            "listed_in",
            "description"
        ]

        df = df.with_columns([
            pl.col(column).str.strip_chars()
            for column in text_columns
        ])

        # Step 6: Create dataset folder if needed
        OUTPUT_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Step 7: Save cleaned dataset
        df.write_csv(OUTPUT_FILE)

        print("\nData cleaning completed successfully!")
        print("Cleaned dataset shape:", df.shape)
        print("Saved file:", OUTPUT_FILE)

        # Step 8: Display cleaned data
        print("\nCleaned dataset preview:")
        print(df.head(5))

    except FileNotFoundError:
        print("\nError: netflix_titles.csv not found!")
        print("Place the original CSV inside the dataset folder.")

    except Exception as error:
        print("\nAn error occurred:", error)


# Main program
if __name__ == "__main__":
    clean_netflix_data()
