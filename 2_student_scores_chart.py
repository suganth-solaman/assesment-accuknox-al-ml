import json
import requests
import matplotlib.pyplot as plt
from pathlib import Path


STUDENTS_API_URL = "http://127.0.0.1:5000/students"
FALLBACK_JSON = Path(__file__).resolve().parent / "data" / "students.json"
CHART_PATH = "student_scores_chart.png"


def fetch_student_scores():
    """Fetch student scores from API, or from local JSON if API is not running."""
    try:
        resp = requests.get(STUDENTS_API_URL, timeout=3)
        resp.raise_for_status()
        return resp.json()
    except (requests.RequestException, requests.ConnectionError):
        if FALLBACK_JSON.exists():
            with open(FALLBACK_JSON, encoding="utf-8") as f:
                return json.load(f)
        raise SystemExit(
            "Could not fetch data. Start the API with:\n"
            "  python -m data.serve_students_api\n"
            "Or ensure data/students.json exists."
        )


def main():
    data = fetch_student_scores()
    names = [d["name"] for d in data]
    scores = [d["score"] for d in data]
    average = sum(scores) / len(scores) if scores else 0

    print(f"Students: {names}")
    print(f"Scores: {scores}")
    print(f"Average score: {average:.2f}")

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(names, scores, color="steelblue", edgecolor="navy")
    ax.axhline(y=average, color="red", linestyle="--", label=f"Average: {average:.2f}")
    ax.set_xlabel("Student")
    ax.set_ylabel("Score")
    ax.set_title("Student Test Scores")
    ax.legend()
    ax.set_ylim(0, 105)
    plt.tight_layout()
    plt.savefig(CHART_PATH, dpi=150)
    plt.close()
    print(f"Bar chart saved to {CHART_PATH}")


if __name__ == "__main__":
    main()
