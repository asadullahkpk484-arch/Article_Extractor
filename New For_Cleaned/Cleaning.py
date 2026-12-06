import os
import pandas as pd

# 1. Load existing cleaned articles (your 604 articles)
cleaned_path = "output/cleaned_articles.csv"
if os.path.exists(cleaned_path):
    existing_df = pd.read_csv(cleaned_path)
    print(f"Loaded existing cleaned articles: {len(existing_df)}")
else:
    existing_df = pd.DataFrame()
    print("No existing cleaned_articles.csv found. Starting fresh.")

# 2. Load new raw articles (7k project)
df = pd.read_csv("output/articles.csv")
df = df.drop(columns=["Website", "Article_URL", "Source"], errors="ignore")
df = df.rename(columns={"Description": "Content"})


def analysis(df):
    print("\n--- Data Types ---")
    print(df.dtypes)
    print("\n--- Missing Values ---")
    print(df.isna().sum())
    print("\n--- Dataset Shape ---")
    print(df.shape)


def rmove_mediia_articles(df):
    media_pattern = (
        r"<video|<img|<iframe|youtube\.com|youtu\.be|watch video|"
        r"photo gallery|picture gallery|\[video\]|\[image\]|"
        r"recorded on|full video|video interview|live stream|webinar"
    )
    df = df[~df["Content"].str.contains(media_pattern, case=False, regex=True, na=False)]
    df = df[~df["Title"].str.contains(media_pattern, case=False, regex=True, na=False)]
    return df


def cleaner(df):
    df = df.dropna(subset=["Title", "Content"]).copy()

    df["Category"] = df["Category"].fillna("unknown")
    df["Author"] = df["Author"].fillna("unknown")

    # Clean Published Date
    df["Published_Date"] = pd.to_datetime(df["Published_Date"], errors="coerce", utc=True)


    # Clean text columns
    text_cols = ["Title", "Author", "Category", "Content"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.lower()
            df[col] = df[col].str.replace(r"<[^>]+>", "", regex=True)
            df[col] = df[col].str.replace(r"http\S+|www\S+|https\S+", "", regex=True)
            df[col] = df[col].str.replace(r"\S+@\S+\.\S+", "", regex=True)
            df[col] = df[col].str.replace(r'[^a-z0-9\s.,!?\'"-]', "", regex=True)
            df[col] = df[col].str.replace(r"\s+", " ", regex=True)

    df = df[df["Content"] != ""]
    df = df[df["Title"] != ""]
    return df


def manage_duplicates(df):
    return df.drop_duplicates(subset=["Title"], keep="first")


# 3. Clean the new 7k dataset
print("Original New Data")
analysis(df)

df = rmove_mediia_articles(df)
df = cleaner(df)
df = manage_duplicates(df)

print(f"\nNew valid cleaned articles ready to merge: {len(df)}")

# 4. Combine old 604 + new cleaned articles and remove overlaps
if not existing_df.empty:
    existing_df["Published_Date"] = pd.to_datetime(existing_df["Published_Date"], errors="coerce", utc=True)

    combined_df = pd.concat([existing_df, df], ignore_index=True)
    combined_df = manage_duplicates(combined_df)
else:
    combined_df = df

print("\nFinal Combined Dataset")
analysis(combined_df)

# 5. Save back to output/cleaned_articles.csv
combined_df.to_csv(cleaned_path, index=False)
print(f"\nSaved {len(combined_df)} total cleaned articles to {cleaned_path}")
