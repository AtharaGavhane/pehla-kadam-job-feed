from flask import Flask, jsonify, request
from jobfeed.feed import load, search

app = Flask(__name__)
JOBS = load()


def _parse_bool(value, default=True):
    if value is None:
        return default
    v = value.strip().lower()
    if v in {"0", "false", "no", "off"}:
        return False
    if v in {"1", "true", "yes", "on"}:
        return True
    return default


@app.get("/")
def index():
    return jsonify(
        {
            "service": "Pehla Kadam Job Feed API",
            "endpoints": {
                "jobs": "/jobs?city=Pune&q=analyst&fresher_only=true",
                "health": "/health",
            },
        }
    )


@app.get("/health")
def health():
    return jsonify({"status": "ok", "total_raw_jobs": len(JOBS)})


@app.get("/jobs")
def get_jobs():
    city = request.args.get("city")
    q = request.args.get("q")
    fresher_only = _parse_bool(request.args.get("fresher_only"), default=True)
    results = search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
    return jsonify(
        {
            "count": len(results),
            "filters": {
                "city": city,
                "q": q,
                "fresher_only": fresher_only,
            },
            "jobs": results,
        }
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
