import pandas as pd

from config.settings import CSV_COLUMNS


def clean_articles(articles):

    if not articles:

        return pd.DataFrame(
            columns=CSV_COLUMNS
        )

    # Convert into DataFrame

    df = pd.DataFrame(articles)

    # Ensure required columns exist

    for column in CSV_COLUMNS:

        if column not in df.columns:

            df[column] = ""

    # Keep required columns only

    df = df[CSV_COLUMNS]

    # Clean text columns

    for column in CSV_COLUMNS:

        df[column] = (
            df[column]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.replace(
                r"\s+",
                " ",
                regex=True
            )
        )

    # Remove empty titles

    df = df[
        df["Title"].str.len() > 0
    ]

    # Remove articles with short content

    df = df[
        df["Description"].str.len() >= 300
    ]

    # Remove empty URLs

    df = df[
        df["Article_URL"].str.len() > 0
    ]

    # Remove duplicate URLs

    df = df.drop_duplicates(
        subset=["Article_URL"],
        keep="first"
    )

    # Reset index

    df = df.reset_index(drop=True)

    return df


# ==========================================
# SAVE ARTICLES
# ==========================================

def save_articles(articles, output_file):

    # Clean all existing + newly collected articles
    df = clean_articles(articles)

    # Save complete dataset
    df.to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig"
    )

    print("\n========== CSV REPORT ==========")

    print("Total Articles Saved:", len(df))

    print("CSV File:", output_file)

    print("================================")

    return df