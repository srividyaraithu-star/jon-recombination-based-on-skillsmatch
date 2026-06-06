import sqlite3
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def match_jobs(user_skills, user_location):
    conn = sqlite3.connect("database.db")

    # Load jobs into DataFrame
    df = pd.read_sql_query("SELECT * FROM jobs", conn)
    conn.close()

    if df.empty:
        return []

    df["skills"] = df["skills"].fillna("")
    df["location"] = df["location"].fillna("")
    df["title"] = df["title"].fillna("")

    # Combine skills + location
    df["combined"] = df["skills"] + " " + df["location"]

    # Add user input
    user_input = f"{user_skills or ''} {user_location or ''}".strip()
    if not user_input:
        return []

    # Vectorization
    cv = CountVectorizer()
    vectors = cv.fit_transform(df["combined"].tolist() + [user_input])

    # Cosine similarity
    similarity = cosine_similarity(vectors)

    # Get similarity scores with user input (last row)
    scores = similarity[-1][:-1]

    # Add scores to dataframe
    df["score"] = scores

    # Sort by best match
    df = df.sort_values(by="score", ascending=False)

    # Filter only good matches
    df = df[df["score"] > 0]

    # Convert to list of dict
    result = df[["title", "skills", "location"]].to_dict(orient="records")

    return result
