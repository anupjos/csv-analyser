# csv-analyser

A small command-line tool that reads a CSV file and prints a summary:

- Total number of rows
- Column names
- `min`, `mean`, and `max` for every column whose values are all numeric

Only the Python standard library is used at runtime. `pytest` is used for tests.

## Requirements

- Python 3.10 or newer

## Setup

From the project root:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Running the tool

With the virtual environment active:

```bash
python -m csv_analyser path/to/your.csv
```

Example, using the test fixture that ships with the project:

```bash
python -m csv_analyser tests/sample.csv
```

Expected output:

```
Rows: 4
Columns (4): name, age, score, city

Numeric columns:
  age    min=25  mean=32.5  max=40
  score  min=60  mean=79    max=95.5
```

## Running the tests

```bash
pytest
```

## Errors

The tool exits with code `2` and writes a message to stderr if:

- the file does not exist
- the file does not have a `.csv` extension
- the file is empty, not valid UTF-8, or has rows with the wrong number of columns

## Project layout

```
csv-analyser/
├── csv_analyser/
│   ├── __init__.py
│   ├── __main__.py     # enables `python -m csv_analyser`
│   ├── cli.py          # argparse + exit codes
│   └── analyser.py     # CSV reading and stats
├── tests/
│   ├── test_analyser.py
│   └── sample.csv
├── requirements.txt
└── README.md
```
