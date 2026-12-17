# AccuKnox Assignment 1

Karan Katte

## Run the scripts

Use Python 3.10 or newer. Open a terminal in this folder. The first two scripts use public APIs and need internet access. Only the chart needs Matplotlib.

```text
python -m pip install -r requirements.txt
python books.py "the lord of the rings" --limit 5
python student_scores.py
python import_users.py sample_users.csv
```

The book and CSV scripts default to `assignment.sqlite3`. Use `--db fresh.sqlite3` with both scripts to reproduce the run in a fresh database. The chart is saved as `student_scores.png`. Use `--output exam_scores.png` to change the filename.

## 1. Book API and SQLite

`books.py` requests the work ID, title, authors and first publication year from Open Library. The work ID is the SQLite primary key, so a repeat search updates existing works. After saving the results, the script reads the matching rows back from SQLite and prints them. Missing authors and years are stored as SQL `NULL`. Publication years are taken from the catalog. [Open Library Search API](https://openlibrary.org/dev/docs/api/search)

The example query saved five works, including *The Fellowship of the Ring* by J.R.R. Tolkien, listed as first published in 1954.

## 2. Student exam scores

`student_scores.py` downloads the ZIP from Kaggle's public API and reads the exam CSV in memory. It uses only the math, reading and writing columns. Each student has one score per subject, so taking the mean of the three subject averages gives the overall average across all scores. [Students Performance in Exams](https://www.kaggle.com/datasets/spscientist/students-performance-in-exams)

The dataset has 1,000 student rows. The averages out of 100 were **66.09** for math, **69.17** for reading, **68.05** for writing and **67.77** overall.

![Bar chart of the three subject averages and the overall average]

## 3. CSV import

`import_users.py` expects a UTF-8 CSV with `name` and `email` headers. It trims both values, stores emails in lowercase and checks the full file before inserting any user rows. Inserts run in one SQLite transaction. If an email is already present, the row is skipped and the stored name is kept.

The sample file uses fictional users. A fresh run inserted three rows. A second run inserted zero and reported three duplicates.

## 4. Python code sample

The HotelIQ backtest compares Prophet and XGBoost over the same held-out period and uses their forecasts to simulate pricing on historical bookings. [HotelIQ forecast and revenue backtest](https://github.com/karan00190/HotelIQ_Revenue_Management_Platform/blob/main/backend/app/services/backtest_service.py)

## 5. Database code sample

The Azzurro dashboard queries combine date and property filters, weekly rating aggregates and a paginated review feed. Topics are fetched for the page separately, so a review with several topics occupies one row in the feed. [Azzurro SQLite reporting queries](https://github.com/karan00190/azzurro-review-insights/blob/main/src/storage/dashboard.py)