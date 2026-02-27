from flask import Flask, request, jsonify
from google.cloud import storage, bigquery
import os
import datetime

app = Flask(__name__)

# ── helpers ──────────────────────────────────────────────────────────────────

def get_bucket():
    bucket_name = os.environ.get("BUCKET_NAME")
    if not bucket_name:
        raise ValueError("BUCKET_NAME environment variable is not set.")
    client = storage.Client()
    return client.bucket(bucket_name), bucket_name

# ── routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def home():
    return (
        "<h2>🎬 Movie Review Tracker</h2>"
        "<ul>"
        "  <li><b>GET  /save-review?movie=TITLE&rating=8&review=TEXT</b> — save a review</li>"
        "  <li><b>GET  /reviews</b>                                      — list saved reviews</li>"
        "  <li><b>GET  /top-movies</b>                                   — top IMDB movies</li>"
        "</ul>"
    )


@app.route("/save-review")
def save_review():
    """Save a movie review as a .txt file in Cloud Storage."""
    movie  = request.args.get("movie",  "Unknown Movie")
    rating = request.args.get("rating", "N/A")
    review = request.args.get("review", "No review text provided.")

    try:
        bucket, bucket_name = get_bucket()
    except ValueError as e:
        return str(e), 500

    timestamp  = datetime.datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    # sanitize movie name for use as a filename
    safe_name  = "".join(c if c.isalnum() else "_" for c in movie)
    blob_name  = f"reviews/{safe_name}_{timestamp}.txt"

    content = (
        f"Movie  : {movie}\n"
        f"Rating : {rating}/10\n"
        f"Date   : {timestamp}\n"
        f"Review : {review}\n"
    )

    blob = bucket.blob(blob_name)
    blob.upload_from_string(content, content_type="text/plain")

    return jsonify({
        "message": f"Review saved!",
        "file":    blob_name,
        "bucket":  bucket_name
    })


@app.route("/reviews")
def list_reviews():
    """List all saved reviews from Cloud Storage."""
    try:
        bucket, bucket_name = get_bucket()
    except ValueError as e:
        return str(e), 500

    blobs = list(bucket.list_blobs(prefix="reviews/"))
    if not blobs:
        return jsonify({"message": "No reviews saved yet.", "reviews": []})

    reviews = []
    for blob in blobs:
        text = blob.download_as_text()
        reviews.append({
            "file":    blob.name,
            "content": text
        })

    return jsonify({"total": len(reviews), "reviews": reviews})


@app.route("/top-movies")
def top_movies():
    """Query the IMDB public dataset for top-rated movies."""
    client = bigquery.Client()

    query = """
        SELECT
            primary_title   AS title,
            start_year      AS year,
            average_rating  AS rating,
            num_votes
        FROM
            `bigquery-public-data.imdb.title_basics`
        JOIN
            `bigquery-public-data.imdb.title_ratings` USING (tconst)
        WHERE
            title_type    = 'movie'
            AND num_votes > 50000
            AND start_year IS NOT NULL
        ORDER BY
            average_rating DESC,
            num_votes DESC
        LIMIT 10
    """

    try:
        results = client.query(query).result()
        movies  = [
            {
                "title":     row.title,
                "year":      row.year,
                "rating":    float(row.rating),
                "num_votes": row.num_votes
            }
            for row in results
        ]
        return jsonify({"top_movies": movies})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)