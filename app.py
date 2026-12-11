"""Streamlit entry point for the UCU Wi-Fi Performance Monitoring Dashboard."""
from pathlib import Path
import pandas as pd
import streamlit as st

from wifi_monitor.models import WiFiMeasurement, Location
from wifi_monitor.storage import MeasurementRepository
from wifi_monitor.validation import MeasurementValidator
from wifi_monitor.analysis import PerformanceAnalyzer
from wifi_monitor.reporting import ReportGenerator

ROOT = Path(__file__).parent
DB_PATH = ROOT / "data" / "wifi_measurements.db"
SAMPLE_PATH = ROOT / "data" / "sample_measurements.csv"

st.set_page_config(page_title="UCU Wi-Fi Monitor", page_icon="📶", layout="wide")
st.title("📶 UCU Campus Wi-Fi Performance Monitor")
st.caption("Record, analyse and compare measured Wi-Fi performance. Sample records are illustrative, not official UCU network statistics.")

repo = MeasurementRepository(DB_PATH)
repo.initialize()

with st.sidebar:
    st.header("Add a measurement")
    location_name = st.selectbox("Campus location", ["Library", "Computer Laboratory", "Lecture Room", "Administration Block", "Other"])
    if location_name == "Other":
        location_name = st.text_input("Specify location", value="Other")
    measured_at = st.text_input("Date and time (ISO format)", value=pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"))
    download = st.number_input("Download speed (Mbps)", min_value=0.0, value=20.0, step=0.5)
    upload = st.number_input("Upload speed (Mbps)", min_value=0.0, value=8.0, step=0.5)
    latency = st.number_input("Latency (ms)", min_value=0.0, value=35.0, step=1.0)
    submitted_by = st.text_input("Recorded by (optional)", value="")
    if st.button("Save measurement", type="primary"):
        try:
            measurement = WiFiMeasurement(
                measured_at=measured_at, location=Location(location_name),
                download_mbps=download, upload_mbps=upload,
                latency_ms=latency, recorded_by=submitted_by
            )
            MeasurementValidator.validate(measurement)
            repo.add(measurement)
            st.success("Measurement saved.")
        except (ValueError, TypeError) as exc:
            st.error(f"Could not save measurement: {exc}")

col_a, col_b = st.columns([1, 1])
with col_a:
    if st.button("Load illustrative sample data"):
        try:
            df_sample = pd.read_csv(SAMPLE_PATH)
            count = 0
            for _, row in df_sample.iterrows():
                m = WiFiMeasurement(
                    measured_at=str(row["measured_at"]),
                    location=Location(str(row["location"])),
                    download_mbps=float(row["download_mbps"]),
                    upload_mbps=float(row["upload_mbps"]),
                    latency_ms=float(row["latency_ms"]),
                    recorded_by=str(row.get("recorded_by", "Sample dataset"))
                )
                MeasurementValidator.validate(m)
                repo.add(m)
                count += 1
            st.success(f"Loaded {count} sample records. They are illustrative only.")
        except Exception as exc:
            st.error(f"Sample data could not be loaded: {exc}")

with col_b:
    if st.button("Clear all stored measurements"):
        repo.clear()
        st.warning("All locally stored measurements were deleted.")

records = repo.get_all()
if not records:
    st.info("No measurements yet. Add one in the sidebar or load the illustrative sample dataset.")
    st.stop()

df = pd.DataFrame(records)
df["measured_at"] = pd.to_datetime(df["measured_at"], errors="coerce")
locations = ["All"] + sorted(df["location"].dropna().unique().tolist())
selected_location = st.selectbox("Filter by location", locations)
filtered = df if selected_location == "All" else df[df["location"] == selected_location]

summary = PerformanceAnalyzer.summarize(filtered)
m1, m2, m3, m4 = st.columns(4)
m1.metric("Measurements", f"{len(filtered)}")
m2.metric("Mean download", f"{summary['mean_download']:.2f} Mbps")
m3.metric("Mean upload", f"{summary['mean_upload']:.2f} Mbps")
m4.metric("Mean latency", f"{summary['mean_latency']:.2f} ms")

st.subheader("Measurements")
st.dataframe(filtered.sort_values("measured_at", ascending=False), use_container_width=True)

st.subheader("Performance by location")
comparison = PerformanceAnalyzer.by_location(filtered)
if not comparison.empty:
    st.bar_chart(comparison[["download_mbps", "upload_mbps"]])
    st.line_chart(comparison[["latency_ms"]])
else:
    st.info("There are no records for this filter.")

st.subheader("Performance over time")
time_df = filtered.dropna(subset=["measured_at"]).sort_values("measured_at").set_index("measured_at")
if not time_df.empty:
    st.line_chart(time_df[["download_mbps", "upload_mbps", "latency_ms"]])

csv_bytes = filtered.to_csv(index=False).encode("utf-8")
st.download_button("Download filtered measurements (CSV)", csv_bytes, "ucu_wifi_measurements.csv", "text/csv")
report = ReportGenerator.to_csv_bytes(filtered)
st.download_button("Download analysis summary (CSV)", report, "ucu_wifi_summary.csv", "text/csv")

st.caption("Interpretation note: higher throughput is generally preferable; lower latency is generally preferable. Results depend on device, test method, network load and measurement conditions.")
