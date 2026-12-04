import csv
import json
import os
import urllib.request
import urllib.error


def classify_report(report_text: str) -> str:
    """Send a report to the Ollama API and get its classification."""

    prompt = f"""You are a support ticket classifier.

Classify the report into exactly ONE of these three categories:

1. Bug: The user reports that something is broken, crashes, or does not work as expected.
2. Question: The user asks for information, instructions, or help using the application.
3. Feature request: The user suggests adding a new feature or functionality.

Examples:

Report: The application crashes when I click Save.
Category: Bug

Report: How can I change my account password?
Category: Question

Report: It would be useful to have a dark mode.
Category: Feature request

Now classify this report:

{report_text}

Return only one category name: Bug, Question, or Feature request.
Category:"""

    data = {
        "model": "llama3.2:latest",
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0
        }
    }

    json_data = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=json_data,
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(req) as response:
            result = response.read().decode("utf-8")
            parsed = json.loads(result)
            response_text = parsed.get("response", "").strip()

            print(f"  Raw model response: {response_text!r}")

            category = extract_category(response_text)
            return category

    except urllib.error.HTTPError as e:
        print(f"API error: {e.code} {e.reason}")
        return "Question"

    except Exception as e:
        print(f"Unexpected error: {e}")
        return "Question"


def extract_category(response_text: str) -> str:
    """Extract one valid category from the model response."""

    valid = {"Bug", "Question", "Feature request"}
    response_lower = response_text.lower().strip()

    for category in valid:
        if response_lower == category.lower():
            return category

    for category in valid:
        if category.lower() in response_lower:
            return category

    return "Question"


def main():
    REPORTS_FOLDER = "reports"

    if not os.path.isdir(REPORTS_FOLDER):
        print(f'Error: Folder "{REPORTS_FOLDER}" not found.')
        return

    txt_files = []

    for fname in sorted(os.listdir(REPORTS_FOLDER)):
        if fname.endswith(".txt"):
            txt_files.append(fname)

    if not txt_files:
        print("No .txt files found in the reports folder.")
        return

    results = []

    for fname in txt_files:
        filepath = os.path.join(REPORTS_FOLDER, fname)
        print(f"Processing {fname}...")

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                report_text = f.read().strip()

        except Exception as e:
            print(f"  Error reading file: {e}")
            continue

        if not report_text:
            print(f"  Warning: {fname} is empty, skipping.")
            continue

        try:
            category = classify_report(report_text)

        except Exception as e:
            print(f"  API error processing {fname}: {e}")
            category = "Question"

        valid_categories = {"Bug", "Question", "Feature request"}

        if category not in valid_categories:
            print(f'  Warning: Unexpected category "{category}", defaulting to "Question".')
            category = "Question"

        results.append((fname, category))
        print(f"  Classified as: {category}")

    summary_path = os.path.join(REPORTS_FOLDER, "summary.csv")

    try:
        with open(summary_path, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["filename", "category"])
            writer.writerows(results)

        print(f"\nSuccess! Results saved to {summary_path}")

    except Exception as e:
        print(f"Error writing summary CSV: {e}")


if __name__ == "__main__":
    main()
