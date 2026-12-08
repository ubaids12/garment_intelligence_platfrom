from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def stub_semantic_pipeline(monkeypatch):
    monkeypatch.setattr(
        "backend.services.analysis_service.generate_embeddings",
        lambda texts: [[1.0, 0.0] for _ in texts],
    )
    monkeypatch.setattr(
        "backend.services.analysis_service.match_attributes",
        lambda texts, embeddings: [{"fabric": 0.91} for _ in texts],
    )
    monkeypatch.setattr(
        "backend.services.analysis_service.cluster_feedback",
        lambda texts, embeddings: [0 for _ in texts],
    )


def test_health_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Garment Intelligence API is running"}


def test_cors_allows_local_frontend_origin():
    response = client.options(
        "/datasets",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_cors_does_not_allow_unconfigured_origin():
    response = client.options(
        "/datasets",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert "access-control-allow-origin" not in response.headers


def test_match_reviewers_returns_ranked_matches_with_explanations():
    response = client.post(
        "/match-reviewers",
        json={
            "garment_category": "Jeans",
            "required_fit": "Slim",
            "fabric": "Denim",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["reviewer_count"] == 8
    assert body["matches"][0]["reviewer_id"] == "P001"
    assert body["matches"][0]["rank"] == 1
    assert body["matches"][0]["match_score"] == 100
    assert set(body["matches"][0]["components"]) == {
        "fit",
        "category",
        "preference",
        "experience",
    }
    assert all(
        component["explanation"]
        for component in body["matches"][0]["components"].values()
    )
    assert body["matches"] == sorted(
        body["matches"],
        key=lambda match: (-match["match_score"], match["reviewer_id"]),
    )
    stored = client.get(f"/matching/{body['match_run_id']}")
    assert stored.status_code == 200
    assert stored.json()["matches"] == body["matches"]


def test_upload_data_and_analysis_survive_app_restart(monkeypatch):
    stub_semantic_pipeline(monkeypatch)
    csv_content = (
        b"participant_id,category,date,feedback,rating\n"
        b"P001,Jeans,2026-03-01,The cotton fabric feels soft,5\n"
    )
    upload = client.post(
        "/upload",
        files={"file": ("persistent.csv", csv_content, "text/csv")},
    )
    assert upload.status_code == 200
    dataset_id = upload.json()["dataset_id"]

    datasets = client.get("/datasets")
    assert datasets.status_code == 200
    assert datasets.json()[0]["id"] == dataset_id

    dataset_details = client.get(f"/datasets/{dataset_id}")
    assert dataset_details.status_code == 200
    assert dataset_details.json()["processed_record_count"] == 1

    listed_reviews = client.get(f"/datasets/{dataset_id}/reviews")
    assert listed_reviews.status_code == 200
    review_id = listed_reviews.json()["reviews"][0]["id"]

    review = client.get(f"/reviews/{review_id}")
    assert review.status_code == 200
    assert review.json()["feedback"] == "The cotton fabric feels soft"
    assert review.json()["quality_score"]["overall_score"] > 0

    analytics = client.get(f"/analytics/{dataset_id}")
    report = client.get(f"/reports/{dataset_id}")
    assert analytics.status_code == 200
    assert analytics.json()["analytics"]["sentiment"]["total_reviews"] == 1
    assert report.status_code == 200
    assert report.json()["report"] == analytics.json()["analytics"]

    with TestClient(app) as restarted_client:
        after_restart = restarted_client.get(f"/datasets/{dataset_id}")
    assert after_restart.status_code == 200
    assert after_restart.json()["id"] == dataset_id


def test_match_reviewers_rejects_empty_requirement_values():
    response = client.post(
        "/match-reviewers",
        json={
            "garment_category": "Jeans",
            "required_fit": "",
            "fabric": "Denim",
        },
    )

    assert response.status_code == 422


def test_upload_valid_csv(monkeypatch):
    stub_semantic_pipeline(monkeypatch)
    csv_content = (
        b"participant_id,category,date,feedback,rating\n"
        b"P001,Jeans,2026-03-01,The cotton fabric feels soft,5\n"
        b"P002,Jeans,2026-03-02,The sleeves are too tight,2\n"
    )

    response = client.post(
        "/upload",
        files={"file": ("feedback.csv", csv_content, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["message"] == "File uploaded and analyzed successfully"
    assert body["original_records"] == 2
    assert body["processed_records"] == 2
    assert body["removed_records"] == 0
    assert "extracted_attributes" in body["columns"]
    assert "aspect_sentiment" in body["columns"]
    assert "semantic_attributes" in body["columns"]
    assert "semantic_cluster" in body["columns"]
    assert "feedback_quality" in body["columns"]
    assert len(body["preview"]) == 2
    assert body["preview"][0]["aspect_sentiment"]["fabric"]["sentiment"] == "positive"
    assert body["preview"][0]["feedback_quality"]["category"] in {
        "Low",
        "Medium",
        "High",
    }
    assert body["preview"][0]["semantic_attributes"] == {"fabric": 0.91}
    assert body["preview"][0]["semantic_cluster"] == 0
    assert body["analytics"]["sentiment"]["total_reviews"] == 2
    assert body["analytics"]["sentiment"]["counts"] == {
        "positive": 1,
        "negative": 1,
        "neutral": 0,
    }
    assert body["analytics"]["quality"]["total_scored_reviews"] == 2
    assert sum(body["analytics"]["quality"]["category_counts"].values()) == 2
    assert body["analytics"]["categories"]["chart_data"][0]["category"] == "Jeans"
    assert body["analytics"]["trends"]["valid_dates"] == 2
    assert body["analytics"]["common_complaints"]["chart_data"][0]["attributes"] == [
        "fit"
    ]


def test_upload_kaggle_clothing_reviews_schema(monkeypatch):
    stub_semantic_pipeline(monkeypatch)
    csv_content = (
        b"Review Text,Class Name,Rating\n"
        b"The cotton fabric feels soft,Dresses,5\n"
        b"The sleeves are too tight,Pants,2\n"
    )

    response = client.post(
        "/upload",
        files={"file": ("clothing_reviews.csv", csv_content, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["processed_records"] == 2
    assert body["preview"][0]["feedback"] == "The cotton fabric feels soft"
    assert [row["category"] for row in body["analytics"]["categories"]["chart_data"]] == [
        "Dresses",
        "Pants",
    ]


def test_upload_analytics_uses_all_rows_not_only_preview(monkeypatch):
    stub_semantic_pipeline(monkeypatch)
    csv_content = (
        b"category,feedback\n"
        b"Jeans,The fabric feels soft\n"
        b"Jeans,The sleeves are too tight\n"
        b"Shirt,The design looks beautiful\n"
        b"Shirt,The material feels rough\n"
        b"Dress,The style is good\n"
        b"Dress,The fit is uncomfortable\n"
    )

    response = client.post(
        "/upload",
        files={"file": ("analytics.csv", csv_content, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["processed_records"] == 6
    assert len(body["preview"]) == 5
    assert body["analytics"]["sentiment"]["total_reviews"] == 6
    assert sum(
        category["total_reviews"]
        for category in body["analytics"]["categories"]["chart_data"]
    ) == 6


def test_upload_5000_reviews(monkeypatch):
    stub_semantic_pipeline(monkeypatch)
    rows = [
        f"Jeans,The fit is comfortable but the fabric is rough review {index}"
        for index in range(5000)
    ]
    csv_content = ("category,feedback\n" + "\n".join(rows) + "\n").encode()

    response = client.post(
        "/upload",
        files={"file": ("large_feedback.csv", csv_content, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["original_records"] == 5000
    assert body["processed_records"] == 5000
    assert body["analytics"]["sentiment"]["total_reviews"] == 5000

    saved_reviews = client.get(
        f"/datasets/{body['dataset_id']}/reviews?limit=1"
    )
    assert saved_reviews.status_code == 200
    assert saved_reviews.json()["total_reviews"] == 5000


def test_upload_pdf_is_rejected():
    response = client.post(
        "/upload",
        files={"file": ("feedback.pdf", b"%PDF-1.4", "application/pdf")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Please upload a CSV file"


def test_upload_csv_without_feedback_column():
    response = client.post(
        "/upload",
        files={
            "file": (
                "missing-feedback.csv",
                b"participant_id,rating\nP001,5\n",
                "text/csv",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Missing required feedback column"


def test_upload_empty_csv():
    response = client.post(
        "/upload",
        files={"file": ("empty.csv", b"", "text/csv")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Uploaded file is empty"


def test_upload_removes_missing_and_duplicate_records(monkeypatch):
    stub_semantic_pipeline(monkeypatch)
    csv_content = (
        b"feedback,rating\n"
        b"The cotton fabric feels soft,5\n"
        b"The cotton fabric feels soft,5\n"
        b",2\n"
        b"  ,3\n"
    )

    response = client.post(
        "/upload",
        files={"file": ("cleanup.csv", csv_content, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["original_records"] == 4
    assert body["processed_records"] == 1
    assert body["removed_records"] == 3
