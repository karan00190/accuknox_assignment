import argparse
import csv
from io import BytesIO, TextIOWrapper
from pathlib import Path

from statistics import mean
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure


DATASET_URL = "https://www.kaggle.com/api/v1/datasets/download/spscientist/students-performance-in-exams"
SUBJECT_COLUMNS = {"Math": "math score", "Reading": "reading score", "Writing": "writing score"}


def fetch_scores():
    request = Request(DATASET_URL, headers={"User-Agent": "DataAssignment/1.0"})
    with urlopen(request, timeout=20) as response:
        archive_data = response.read()

    scores = {subject: [] for subject in SUBJECT_COLUMNS}
    with ZipFile(BytesIO(archive_data)) as archive, archive.open("StudentsPerformance.csv") as file:
        reader = csv.DictReader(TextIOWrapper(file, encoding="utf-8-sig", newline=""), strict=True)
        if not set(SUBJECT_COLUMNS.values()).issubset(reader.fieldnames or []):
            raise ValueError("The dataset is missing one or more exam score columns.")

        for row in reader:
            for subject, column in SUBJECT_COLUMNS.items():
                try:
                    score = int(row[column])
                except (TypeError, ValueError) as error:
                    raise ValueError(f"Invalid {subject.lower()} score on CSV line {reader.line_num}.") from error
                if not 0 <= score <= 100:
                    raise ValueError(f"Invalid {subject.lower()} score on CSV line {reader.line_num}.")
                scores[subject].append(score)

    count = len(scores["Math"])
    if count == 0:
        raise ValueError("The API returned no student records.")
    return scores, count


def save_chart(averages, student_count, output):
    figure = Figure(figsize=(7, 3.6), layout="constrained", facecolor="white")
    FigureCanvasAgg(figure)
    ax = figure.subplots()
    bars = ax.bar(
        list(averages), list(averages.values()), width=0.57,
        color=["#427894", "#427894", "#427894", "#234442"],
    )
    ax.bar_label(bars, fmt="%.2f", padding=4, color="#203543")
    ax.set_title(f"Average exam scores ({student_count:,} students)", loc="left", pad=12)
    ax.set_ylabel("Score out of 100")
    ax.set_ylim(0, 100)
    ax.set_yticks(range(0, 101, 20))
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dbe3e8")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0)
    figure.savefig(output, dpi=180)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("student_scores.png"))
    args = parser.parse_args()

    try:
        scores, count = fetch_scores()
        averages = {subject: mean(values) for subject, values in scores.items()}
        averages["Overall"] = mean(averages.values())
        save_chart(averages, count, args.output)
    except (OSError, ValueError, KeyError, csv.Error, BadZipFile) as error:
        parser.exit(1, f"Could not process student scores: {error}\n")

    print(f"Student records: {count:,}")
    for subject, average in averages.items():
        print(f"{subject}: {average:.2f}/100")
    print(f"Chart saved to {args.output}")


if __name__ == "__main__":
    main()