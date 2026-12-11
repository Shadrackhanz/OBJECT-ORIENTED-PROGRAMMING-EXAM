# UCU Campus Wi-Fi Performance Monitor

A Python/Streamlit application for recording, storing, analysing and comparing Wi-Fi measurements at selected campus locations.

## Features
- Record date/time, location, download speed, upload speed and latency.
- Validate input values and ISO-formatted timestamps.
- Store measurements in SQLite.
- Load a clearly labelled illustrative CSV dataset.
- Filter records by location; view summary metrics, tables and charts.
- Export filtered records and location summaries as CSV.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Open the local URL printed by Streamlit.

## Run tests
```bash
python -m unittest discover -s tests -v
```

## Important data note
The included CSV contains illustrative sample values only. It is not an official UCU network dataset and must not be presented as measured institutional performance. Replace it with properly collected measurements for empirical conclusions.

## OOP design
- `WiFiMeasurement` and `Location`: domain entities.
- `MeasurementRepository`: persistence abstraction around SQLite.
- `Validator` / `MeasurementValidator`: validation interface and implementation.
- `Analyzer` / `PerformanceAnalyzer`: analysis interface and implementation.
- `ReportGenerator`: export responsibility.
- The dashboard depends on these components rather than embedding all logic in the UI.

## Repository
Create a GitHub repository and replace the report's GitHub placeholder with its actual URL after pushing this project.
