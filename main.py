import pandas as pd
import matplotlib.pyplot as plt
import ast
import os
import json
from pathlib import Path

# === FILE PATHS ===
base_dir = Path(__file__).parent  # Folder containing this script
path_to_csv = base_dir / "movies_metadata.csv"
output_folder = base_dir

print("🎬 Loading dataset...")
df = pd.read_csv(path_to_csv, encoding='utf-8', low_memory=False)
# === DATA CLEANING ===
df['release_date'] = pd.to_datetime(df['release_date'], errors="coerce")
df['release_year'] = df['release_date'].dt.year

# Convert budget and revenue to numeric
df['budget'] = pd.to_numeric(df['budget'], errors='coerce')
df['revenue'] = pd.to_numeric(df['revenue'], errors='coerce')

# Clean genres (convert stringified JSON to lists)
def safe_parse_genres(x):
    try:
        genres = ast.literal_eval(x)
        return [g['name'] for g in genres] if isinstance(genres, list) else []
    except:
        return []

df['genres'] = df['genres'].apply(safe_parse_genres)

# Drop rows missing title or release_year
df = df.dropna(subset=['title', 'release_year'])

# Compute ROI (Return on Investment)
df['roi'] = df.apply(lambda x: x['revenue'] / x['budget'] if x['budget'] > 0 else None, axis=1)

# Save cleaned dataset
cleaned_path = os.path.join(output_folder, "movies_metadata_clean.csv")
df.to_csv(cleaned_path, index=False, encoding='utf-8-sig')
print(f"✅ Cleaned dataset saved as {cleaned_path}")

# === VISUALIZATION SECTION ===
print("📊 Generating visuals...")

# --- 1️⃣ Top Genres ---
genre_rows = []
for _, row in df.iterrows():
    for g in row['genres']:
        genre_rows.append({'genre': g, 'vote_average': row['vote_average'], 'budget': row['budget'], 'revenue': row['revenue']})

genre_df = pd.DataFrame(genre_rows)
top_genres = genre_df['genre'].value_counts().nlargest(10)

plt.figure(figsize=(10,6))
top_genres.plot(kind='bar', color='teal')
plt.title("Top 10 Most Common Movie Genres")
plt.xlabel("Genre")
plt.ylabel("Number of Movies")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(output_folder, "top_genres.png"), dpi=150)
print("📊 Saved: top_genres.png")

# --- 2️⃣ Average Ratings Over Time ---
ratings_by_year = df.groupby('release_year')['vote_average'].mean().dropna()
plt.figure(figsize=(10,6))
plt.plot(ratings_by_year.index, ratings_by_year.values, color='brown', linewidth=2)
plt.title("Average Movie Ratings Over Time")
plt.xlabel("Release Year")
plt.ylabel("Average Rating")
plt.tight_layout()
plt.savefig(os.path.join(output_folder, "ratings_over_time.png"), dpi=150)
print("📊 Saved: ratings_over_time.png")

# --- 3️⃣ Top Genres Over Time (by count) ---
genre_years = []
for _, row in df.iterrows():
    for g in row['genres']:
        genre_years.append({'genre': g, 'year': row['release_year']})

genre_years_df = pd.DataFrame(genre_years)
top_genres_overall = genre_years_df['genre'].value_counts().nlargest(5).index
filtered = genre_years_df[genre_years_df['genre'].isin(top_genres_overall)]
trend = filtered.groupby(['year', 'genre']).size().unstack().fillna(0)

plt.figure(figsize=(10,6))
trend.plot(kind='line', linewidth=2)
plt.title("Top 5 Genres Over Time")
plt.xlabel("Year")
plt.ylabel("Number of Movies")
plt.legend(title="Genre")
plt.tight_layout()
plt.savefig(os.path.join(output_folder, "genres_over_time.png"), dpi=150)
print("📊 Saved: genres_over_time.png")

# --- 4️⃣ Budget vs Revenue Scatterplot ---
plt.figure(figsize=(8,6))
plt.scatter(df['budget'], df['revenue'], alpha=0.5, color='orange')
plt.title("Budget vs Revenue")
plt.xlabel("Budget ($)")
plt.ylabel("Revenue ($)")
plt.xscale('log')
plt.yscale('log')
plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(output_folder, "budget_vs_revenue.png"), dpi=150)
print("📊 Saved: budget_vs_revenue.png")

# === EXPORT DATA FOR WEB DASHBOARD ===
json_path = os.path.join(output_folder, "data.json")
df_for_json = df[['title', 'genres', 'release_year', 'vote_average', 'budget', 'revenue', 'roi']].fillna(0)
df_for_json.to_json(json_path, orient='records', indent=2)
print(f"✅ Exported data.json to {json_path}")

print(f"✅ All visuals and data saved in: {output_folder}")