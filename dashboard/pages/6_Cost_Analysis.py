"""
Cost Analysis Dashboard - Usage-Based Estimation
"""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd

# Add project root to path
ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Page config MUST be first Streamlit command
st.set_page_config(
    page_title="Cost Analysis",
    page_icon="💰",
    layout="wide"
)

from utils.session_handler import require_login
from utils.db_postgres import db

# Require login
require_login()

st.title("💰 Cost Analysis")
st.write("Estimate infrastructure costs based on your real resource usage")
st.write("---")

# === CONFIGURATION PANEL ===
col1, col2, col3 = st.columns(3)

with col1:
    period = st.selectbox(
        "Time Range",
        ["Last 24 hours", "Last 7 days", "Last 30 days"],
        index=1
    )

with col2:
    billing_cycle = st.selectbox(
        "Billing Projection",
        ["Daily", "Monthly (30d)", "Yearly (365d)"],
        index=1
    )

with col3:
    st.write("Usage-based cost model")
    st.caption("Adjust per-unit rates in the sidebar")

# Map period to interval
period_map = {
    "Last 24 hours": "24 hours",
    "Last 7 days": "7 days",
    "Last 30 days": "30 days"
}
interval = period_map[period]

# === SIDEBAR: COST MODEL ===
st.sidebar.header("💵 Cost Model")
st.sidebar.write(
    "Set estimated rates. This is a simplified model, "
    "not tied to any specific cloud provider."
)

cpu_rate = st.sidebar.number_input(
    "CPU cost per 1% hour (€)",
    min_value=0.0,
    value=0.0005,
    step=0.0001,
    format="%.4f"
)

mem_rate = st.sidebar.number_input(
    "Memory cost per 1% hour (€)",
    min_value=0.0,
    value=0.0003,
    step=0.0001,
    format="%.4f"
)

disk_rate = st.sidebar.number_input(
    "Disk cost per 1% hour (€)",
    min_value=0.0,
    value=0.0002,
    step=0.0001,
    format="%.4f"
)

st.sidebar.write("---")
st.sidebar.caption("Example: If CPU is at 50% for 1 hour, cost = 50 × rate.")

# === FETCH METRICS FOR PERIOD ===
try:
    metrics_query = f"""
        SELECT 
            m.timestamp,
            d.device_id,
            d.device_name,
            m.cpu_percent,
            m.memory_percent,
            m.disk_percent
        FROM metrics m
        JOIN devices d ON m.device_id = d.device_id
        WHERE m.timestamp >= NOW() - INTERVAL '{interval}'
        ORDER BY d.device_id, m.timestamp ASC
    """
    rows = db.execute_query(metrics_query)

    if not rows:
        st.warning("⚠️ No metrics available for the selected time range.")
        st.info("💡 Cost analysis will populate as soon as your metrics collector sends more data.")
    else:
        df = pd.DataFrame(rows)

        # Ensure correct types
        for col in ["cpu_percent", "memory_percent", "disk_percent"]:
            df[col] = df[col].astype(float)
        df["timestamp"] = pd.to_datetime(df["timestamp"])

        # === DEVICE FILTER ===
        all_devices = (
            df[["device_id", "device_name"]]
            .drop_duplicates()
            .sort_values("device_name")
        )
        device_lookup = {
            f"{row['device_name']} (ID {row['device_id']})": row["device_id"]
            for _, row in all_devices.iterrows()
        }
        device_labels = list(device_lookup.keys())

        selected_labels = st.multiselect(
            "Filter by devices",
            options=device_labels,
            default=device_labels,
            help="Choose one or more devices to include in the cost analysis."
        )

        if selected_labels:
            selected_ids = [device_lookup[lbl] for lbl in selected_labels]
            df = df[df["device_id"].isin(selected_ids)]
        else:
            st.info("No devices selected. Showing no data.")
            st.stop()

        # === ESTIMATE TIME DELTAS BETWEEN SAMPLES ===
        df = df.sort_values(["device_id", "timestamp"])
        df["next_timestamp"] = df.groupby("device_id")["timestamp"].shift(-1)

        # For the last sample of each device, assume same interval as previous one
        df["prev_timestamp"] = df.groupby("device_id")["timestamp"].shift(1)
        df["delta"] = (df["next_timestamp"] - df["timestamp"]).dt.total_seconds()

        # If delta is NaN or <= 0, use previous delta; if still NaN, default to 30s
        df["delta"] = df.groupby("device_id")["delta"].transform(lambda s: s.ffill())
        df["delta"] = df["delta"].fillna(30)
        df.loc[df["delta"] <= 0, "delta"] = 30

        # Convert to hours
        df["delta_hours"] = df["delta"] / 3600.0

        # === SAMPLING SUMMARY ===
        st.caption(
            f"Sampling summary: {df['device_id'].nunique()} devices, "
            f"{len(df):,} samples, "
            f"median interval ~{df['delta'].median():.1f}s"
        )

        # === COST COMPUTATION ===
        df["cpu_cost"] = df["cpu_percent"] * df["delta_hours"] * cpu_rate
        df["mem_cost"] = df["memory_percent"] * df["delta_hours"] * mem_rate
        df["disk_cost"] = df["disk_percent"] * df["delta_hours"] * disk_rate
        df["total_cost"] = df["cpu_cost"] + df["mem_cost"] + df["disk_cost"]

        # Aggregate by device
        device_costs = df.groupby(["device_id", "device_name"], as_index=False)[
            ["cpu_cost", "mem_cost", "disk_cost", "total_cost"]
        ].sum()

        total_cost_period = device_costs["total_cost"].sum()

        # Projection helpers
        period_hours_map = {
            "Last 24 hours": 24,
            "Last 7 days": 24 * 7,
            "Last 30 days": 24 * 30,
        }
        period_hours = float(period_hours_map.get(period, 24))
        days_in_period = max(period_hours / 24.0, 0.0001)
        per_day_total = total_cost_period / days_in_period

        if billing_cycle.startswith("Daily"):
            total_cost_projected = per_day_total
        elif billing_cycle.startswith("Monthly"):
            total_cost_projected = per_day_total * 30.0
        else:  # Yearly
            total_cost_projected = per_day_total * 365.0

        # === TOP SUMMARY METRICS ===
        col_a, col_b, col_c = st.columns(3)

        with col_a:
            st.metric(
                f"Total cost for {period}",
                f"€{total_cost_period:,.4f}"
            )

        with col_b:
            if billing_cycle.startswith("Daily"):
                label = "Projected daily cost"
                value_str = f"€{per_day_total:,.4f}"
            elif billing_cycle.startswith("Monthly"):
                label = "Projected monthly cost"
                value_str = f"€{total_cost_projected:,.2f}"
            else:
                label = "Projected yearly cost"
                value_str = f"€{total_cost_projected:,.2f}"

            st.metric(label, value_str)

        with col_c:
            avg_cost_per_device = total_cost_period / max(len(device_costs), 1)
            st.metric(
                "Avg cost per device (period)",
                f"€{avg_cost_per_device:,.4f}"
            )

        st.write("---")

        # === COST BREAKDOWN BY DEVICE (WITH PROJECTIONS) ===
        st.subheader("📊 Cost Breakdown by Device")

        device_costs["per_day_cost"] = device_costs["total_cost"] / days_in_period
        device_costs["monthly_cost"] = device_costs["per_day_cost"] * 30.0
        device_costs["yearly_cost"] = device_costs["per_day_cost"] * 365.0

        device_display = device_costs.copy()
        device_display["Period Cost (€)"] = device_display["total_cost"].map(lambda x: f"€{x:,.4f}")
        device_display["Monthly Cost (€)"] = device_display["monthly_cost"].map(lambda x: f"€{x:,.2f}")
        device_display["Yearly Cost (€)"] = device_display["yearly_cost"].map(lambda x: f"€{x:,.2f}")
        device_display["CPU Cost (€)"] = device_display["cpu_cost"].map(lambda x: f"€{x:,.4f}")
        device_display["Memory Cost (€)"] = device_display["mem_cost"].map(lambda x: f"€{x:,.4f}")
        device_display["Disk Cost (€)"] = device_display["disk_cost"].map(lambda x: f"€{x:,.4f}")

        st.dataframe(
            device_display[
                [
                    "device_name",
                    "Period Cost (€)",
                    "Monthly Cost (€)",
                    "Yearly Cost (€)",
                    "CPU Cost (€)",
                    "Memory Cost (€)",
                    "Disk Cost (€)",
                ]
            ].rename(columns={"device_name": "Device"}),
            use_container_width=True,
            height=380,
        )

        st.write("---")

        # === COST OVER TIME (AGGREGATED) ===
        st.subheader("📈 Cost Accumulation Over Time")

        df_time = df.set_index("timestamp").copy()
        cost_over_time = df_time.resample("1H")[["cpu_cost", "mem_cost", "disk_cost", "total_cost"]].sum()
        cost_over_time = cost_over_time[cost_over_time["total_cost"] > 0]

        if cost_over_time.empty:
            st.info("Not enough data to show time-based cost trend yet.")
        else:
            import plotly.graph_objects as go

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=cost_over_time.index,
                y=cost_over_time["total_cost"].cumsum(),
                mode="lines+markers",
                name="Cumulative Cost (€)",
                line=dict(color="#3b82f6", width=3)
            ))
            fig.update_layout(
                xaxis_title="Time",
                yaxis_title="Cumulative Cost (€)",
                hovermode="x unified",
                height=400,
                template="plotly_white"
            )
            st.plotly_chart(fig, use_container_width=True)

        st.write("---")

        # === COST MODEL EXPLANATION ===
        with st.expander("ℹ️ How this cost is calculated"):
            st.markdown(
                """
- This is a *synthetic* cost model based purely on your collected metrics.
- For each metric sample, we estimate the time until the next sample and treat the current CPU/Memory/Disk percentage as constant over that interval.
- Cost is then:  
  - `CPU cost = cpu_percent × hours × CPU rate`  
  - `Memory cost = memory_percent × hours × Memory rate`  
  - `Disk cost = disk_percent × hours × Disk rate`  
- Adjust the rates in the sidebar to approximate your environment or experiment with different scenarios.
                """
            )

except Exception as e:
    st.error(f"❌ Error loading cost analysis: {e}")
    st.info("💡 Check that the database is reachable and the metrics collector is running.")

st.write("---")
st.caption("💡 Cost estimates are illustrative only and not tied to any real billing system.")
