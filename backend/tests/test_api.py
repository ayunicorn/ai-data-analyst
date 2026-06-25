import io

CSV = b"date,region,sales,units\n2026-01-01,North,120,4\n2026-01-02,South,180,6\n2026-01-03,North,150,5\n"


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["version"] == "1.0.0"
    assert response.headers["x-request-id"]


def test_upload_history_detail_and_report(client):
    response = client.post("/api/analyses", files={"file": ("sales.csv", io.BytesIO(CSV), "text/csv")})
    assert response.status_code == 201
    body = response.json()
    assert body["overview"]["rows"] == 3
    assert body["insights"]["source"] == "automated"
    analysis_id = body["id"]

    assert client.get(f"/api/analyses/{analysis_id}").status_code == 200
    history = client.get("/api/analyses").json()["items"]
    assert history[0]["filename"] == "sales.csv"
    paginated = client.get("/api/analyses?limit=1&offset=0").json()
    assert paginated["total"] == 1
    assert paginated["limit"] == 1
    report = client.get(f"/api/analyses/{analysis_id}/report")
    assert report.status_code == 200
    assert "# Data Analysis Report" in report.text


def test_rejects_non_csv_and_empty_csv(client):
    invalid = client.post("/api/analyses", files={"file": ("notes.txt", b"hello", "text/plain")})
    assert invalid.status_code == 415
    empty = client.post("/api/analyses", files={"file": ("empty.csv", b"", "text/csv")})
    assert empty.status_code == 400


def test_openapi_documents_analysis_routes(client):
    schema = client.get("/openapi.json").json()
    upload = schema["paths"]["/api/analyses"]["post"]
    assert upload["summary"] == "Upload and analyze a CSV"
    assert "Analyses" in upload["tags"]
