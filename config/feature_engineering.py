import pandas as pd
import numpy as np

df = pd.read_csv("output/cleaned_articles.csv")
df["Published_Date"] = pd.to_datetime(df["Published_Date"], errors="coerce", utc=True)

df["pub_hour"] = df["Published_Date"].dt.hour.fillna(-1).astype(int)
df["pub_dayofweek"] = df["Published_Date"].dt.dayofweek.fillna(-1).astype(int)
df["pub_month"] = df["Published_Date"].dt.month.fillna(-1).astype(int)
df["is_weekend"] = df["pub_dayofweek"].isin([5, 6]).astype(int)

df["title_word_count"] = df["Title"].astype(str).apply(lambda x: len(x.split()))
df["content_word_count"] = df["Content"].astype(str).apply(lambda x: len(x.split()))
df["content_char_count"] = df["Content"].astype(str).apply(len)

df["avg_word_length"] = np.where(
    df["content_word_count"] > 0,
    df["content_char_count"] / df["content_word_count"],
    0
).round(2)

df["sentence_count"] = df["Content"].astype(str).apply(
    lambda x: max(1, x.count(".") + x.count("!") + x.count("?"))
)

df["has_question"] = df["Title"].astype(str).str.contains(r"\?", regex=True).astype(int)
df["has_exclamation"] = df["Title"].astype(str).str.contains(r"!", regex=True).astype(int)
df["digit_count_title"] = df["Title"].astype(str).str.count(r"\d")

df["is_known_author"] = (df["Author"].astype(str).str.lower() != "unknown").astype(int)
author_counts = df["Author"].value_counts()
df["author_article_count"] = df["Author"].map(author_counts)
df.loc[df["is_known_author"] == 0, "author_article_count"] = 0

print("New Shape:", df.shape)
print("\nSample New Features:")
print(df[["Title", "title_word_count", "content_word_count", "is_weekend", "has_question", "is_known_author"]].head())

df.to_csv("output/featured_articles.csv", index=False)
print("\nSaved to output/featured_articles.csv")
