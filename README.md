# 🎬 Movie Review Tracker — Google Cloud Runner Lab (GCP LAB)

A containerized Flask application deployed on Google Cloud Run that allows users to save and retrieve movie reviews using Google Cloud Storage, and query top-rated movies from the IMDB public dataset on BigQuery.

---

## 📌 Project Overview

This project was built as part of the intermediate Google Cloud Run lab. Instead of a generic demo app, this implements a real-world **Movie Review Tracker** that:

- Accepts movie reviews via URL parameters and stores them as `.txt` files in Cloud Storage
- Retrieves and lists all saved reviews from the storage bucket
- Queries the `bigquery-public-data.imdb` public dataset to fetch the top 10 highest-rated movies

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python + Flask | Web application framework |
| Docker | Containerization |
| Google Cloud Run | Serverless deployment |
| Google Cloud Storage | Storing movie review files |
| Google BigQuery | Querying IMDB public dataset |
| Google Container Registry | Hosting the Docker image |

---

## 📁 Project Structure

```
movie-review-tracker/
├── app.py               # Flask application with all route handlers
├── requirements.txt     # Python dependencies
└── Dockerfile           # Container build instructions
```

---

## 🔌 API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Welcome page with endpoint documentation |
| `/save-review` | GET | Save a movie review to Cloud Storage |
| `/reviews` | GET | List all saved reviews from Cloud Storage |
| `/top-movies` | GET | Query top 10 IMDB movies from BigQuery |

### Example Usage

**Save a review:**
```
/save-review?movie=Inception&rating=9&review=Mind+blowing+film
```

**Parameters:**
- `movie` — movie title (use `+` for spaces)
- `rating` — score out of 10
- `review` — review text (use `+` for spaces)

---

## ⚙️ GCP Resources Used

| Resource | Name |
|---|---|
| GCP Project | `mlops-gcp-lab-cloudrunner` |
| Cloud Run Service | `movie-review-service` |
| Cloud Storage Bucket | `movie-reviews-tracker-cloud-runner` |
| Container Image | `gcr.io/mlops-gcp-lab-cloudrunner/movie-review-tracker` |
| Service Account | `movie-review-sa` |
| Region | `us-central1` |
| BigQuery Dataset | `bigquery-public-data.imdb` |

---

## 🚀 Deployment Steps

### 1. Build the Docker Image
```bash
docker build -t gcr.io/YOUR_PROJECT_ID/movie-review-tracker .
```

### 2. Authenticate and Push to GCR
```bash
gcloud auth configure-docker
docker push gcr.io/YOUR_PROJECT_ID/movie-review-tracker
```

### 3. Deploy to Cloud Run
```bash
gcloud run deploy movie-review-service \
  --image gcr.io/YOUR_PROJECT_ID/movie-review-tracker \
  --region us-central1 \
  --platform managed \
  --allow-unauthenticated \
  --update-env-vars BUCKET_NAME=YOUR_BUCKET_NAME \
  --service-account YOUR_SERVICE_ACCOUNT_EMAIL
```

---

## 🔐 IAM & Authentication

A dedicated service account was created with the following roles:
- `Storage Admin` — to read/write files in Cloud Storage
- `BigQuery User` — to run queries against BigQuery public datasets

The service account is attached directly to the Cloud Run service via the `--service-account` flag, so no credentials are hardcoded in the app.

---

## 📊 Monitoring

After deployment, the following were monitored via the Google Cloud Console:
- **Logs tab** — verified all HTTP requests were logged correctly
- **Metrics tab** — observed request count, latency, CPU and memory usage spikes from test traffic

---

## 🧹 Cleanup

All resources were deleted after the lab to avoid incurring charges:

```bash
# Delete Cloud Run service
gcloud run services delete movie-review-service --region us-central1

# Delete container image
gcloud container images delete gcr.io/YOUR_PROJECT_ID/movie-review-tracker --force-delete-tags

# Delete Cloud Storage bucket
gsutil rm -r gs://YOUR_BUCKET_NAME

# Delete service account
gcloud iam service-accounts delete YOUR_SERVICE_ACCOUNT_EMAIL
```

---

## 📝 Key Learnings

- How to containerize a Python Flask app using Docker and deploy it to Google Cloud Run
- How to integrate Cloud Run with other GCP services (Cloud Storage and BigQuery) using a service account
- How to pass environment variables to a Cloud Run service at deploy time
- How to use BigQuery public datasets (IMDB) without any additional setup
- How to monitor a live Cloud Run service using logs and metrics in the GCP Console