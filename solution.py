"""
Lab 1 - Python Essentials: Files, APIs & JSON (CO1)

Reads student records from a CSV, computes per-student totals and grades using
functions, lists and dictionaries, loads supplementary data from a local JSON
file (or from a public REST API with --api), and saves the combined result to
a new JSON file.
"""

import argparse
import csv
import json
import urllib.request
from pathlib import Path

try:
    import requests
except ImportError:
    requests = None

BASE = Path(__file__).resolve().parent
STUDENTS_CSV = BASE / "students.csv"
SUPPLEMENTARY_JSON = BASE / "supplementary.json"
OUTPUT_JSON = BASE / "combined_result.json"
API_URL = "https://jsonplaceholder.typicode.com/users"


def read_students_csv(path=STUDENTS_CSV):
    """Read the CSV into a list of dictionaries (one dict per student)."""
    students = []
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            students.append({
                "student_id": row["student_id"].strip(),
                "name": row["name"].strip(),
                "marks": [int(row[f"mark{i}"]) for i in (1, 2, 3)],
            })
    return students


def compute_totals_and_grades(students):
    """Use a list for results and a dictionary for fast lookup by student id."""
    results = []
    gradebook = {}
    for student in students:
        marks = student["marks"]                    # list of marks
        total = sum(marks)
        average = total / len(marks)
        if average >= 90:
            grade = "A"
        elif average >= 80:
            grade = "B"
        elif average >= 70:
            grade = "C"
        elif average >= 60:
            grade = "D"
        else:
            grade = "F"
        record = {
            "student_id": student["student_id"],
            "name": student["name"],
            "marks": marks,
            "total": total,
            "average": round(average, 2),
            "grade": grade,
        }
        results.append(record)
        gradebook[record["student_id"]] = record
    return results, gradebook


def load_local_supplementary(path=SUPPLEMENTARY_JSON):
    """Parse the provided sample JSON file."""
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def fetch_supplementary_from_api(url=API_URL):
    """Fetch and parse JSON from a public REST API using requests."""
    if requests is not None:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        return response.json()
    # Fallback when requests is not installed
    with urllib.request.urlopen(url, timeout=15) as response:
        return json.load(response)


def api_records_to_supplementary(api_data, student_ids):
    """Map API records onto student ids so the two datasets can be joined."""
    mapped = {}
    for sid, user in zip(student_ids, api_data):
        mapped[sid] = {
            "source": "public REST API",
            "api_user_id": user.get("id"),
            "email": user.get("email"),
            "company": user.get("company", {}).get("name"),
        }
    return mapped


def combine_results(gradebook, supplementary):
    """Merge the gradebook dictionary with the supplementary dictionary."""
    combined = []
    for sid, record in gradebook.items():
        item = dict(record)
        item["supplementary"] = supplementary.get(sid, {})
        combined.append(item)
    return combined


def save_json(data, path=OUTPUT_JSON):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--api", action="store_true",
        help="fetch supplementary data from the public REST API",
    )
    args = parser.parse_args()

    students = read_students_csv()
    _, gradebook = compute_totals_and_grades(students)

    if args.api:
        print("Fetching supplementary data from:", API_URL)
        supplementary = api_records_to_supplementary(
            fetch_supplementary_from_api(), list(gradebook)
        )
    else:
        print("Loading supplementary data from:", SUPPLEMENTARY_JSON.name)
        supplementary = load_local_supplementary()

    combined = combine_results(gradebook, supplementary)
    out = save_json(combined)

    print(f"\n{'ID':<6}{'Name':<18}{'Total':>7}{'Avg':>8}  Grade")
    for row in combined:
        print(
            f"{row['student_id']:<6}{row['name']:<18}"
            f"{row['total']:>7}{row['average']:>8}  {row['grade']}"
        )
    print("\nSaved combined result to:", out)


if __name__ == "__main__":
    main()
