from app import app
from jobfeed.feed import load, search


def test_search_filters_and_sorts_newest_first():
    jobs = load()
    res = search(jobs, city="bangalore", role_contains="analyst", fresher_only=True)
    dates = [j.get("posted_on", "") for j in res]
    assert dates == sorted(dates, reverse=True)
    for j in res:
        assert j["city"] == "Bengaluru"
        assert "analyst" in j["title"].lower()


def test_jobs_endpoint():
    client = app.test_client()
    resp = client.get("/jobs?city=Pune&q=analyst")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["count"] == len(data["jobs"])
    dates = [j.get("posted_on", "") for j in data["jobs"]]
    assert dates == sorted(dates, reverse=True)
