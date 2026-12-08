"""FixPilot AI Streamlit Dashboard - Python-only version.

Provides a web UI for:
- Viewing fix history
- Run details and status
- Reports and patch visualization
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import sys

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from fixpilot.config import get_config
from fixpilot.storage.database import Storage


st.set_page_config(
    page_title="FixPilot AI Dashboard",
    page_icon="🔧",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(ttl=30)
def load_runs(config: dict, limit: int = 50):
    """Load runs from database."""
    storage = Storage(config.get("FIXPILOT_DB_PATH", "artifacts/fixpilot.sqlite3"))
    return storage.db.list_runs(limit=limit)


@st.cache_data(ttl=30)
def load_run_details(config: dict, run_id: str):
    """Load detailed run information."""
    storage = Storage(config.get("FIXPILOT_DB_PATH", "artifacts/fixpilot.sqlite3"))
    run = storage.db.get_run(run_id)
    if not run:
        return None
    attempts = storage.db.get_run_attempts(run_id)
    return {"run": run, "attempts": attempts}


def format_status(status: str) -> str:
    """Format status with color."""
    colors = {
        "SUCCESS": "🟢",
        "FAILED": "🔴",
        "REPAIR_FAILED": "🔴",
        "PATCH_INVALID": "🔴",
        "TIMEOUT": "🟡",
        "EXECUTION_FAILED": "🔴",
        "NO_TESTS": "⚪",
        "REJECTED": "🟠",
        "CANCELLED": "⚫",
    }
    return f"{colors.get(status.upper(), '⚪')} {status}"


def main():
    config = get_config()
    storage = Storage(config.get("FIXPILOT_DB_PATH", "artifacts/fixpilot.sqlite3"))

    st.title("🔧 FixPilot AI Dashboard")
    st.markdown("**Python Bug Fixer** - Fix failing tests + static analysis")

    # Sidebar
    st.sidebar.header("Navigation")
    page = st.sidebar.radio(
        "Select page",
        ["Run History", "Run Details", "Statistics"],
    )

    if page == "Run History":
        show_run_history(config, storage)
    elif page == "Run Details":
        show_run_details(config)
    elif page == "Statistics":
        show_statistics(config, storage)


def show_run_history(config: dict, storage: Storage):
    """Show run history table."""
    st.header("📋 Run History")

    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        limit = st.number_input("Limit", min_value=10, max_value=500, value=50, step=10)
    with col2:
        status_filter = st.selectbox(
            "Status Filter",
            ["All", "SUCCESS", "FAILED", "REPAIR_FAILED", "TIMEOUT", "NO_TESTS", "REJECTED", "CANCELLED"]
        )
    with col3:
        if st.button("🔄 Refresh"):
            st.cache_data.clear()
            st.rerun()

    runs = load_runs(config, limit)

    if not runs:
        st.info("No runs recorded yet. Run `fixpilot run <path>` to start fixing!")
        return

    # Convert to DataFrame
    df = pd.DataFrame(runs)

    # Apply status filter
    if status_filter != "All" and "status" in df.columns:
        df = df[df["status"].str.upper() == status_filter.upper()]

    if df.empty:
        st.warning(f"No runs with status '{status_filter}'")
        return

    # Format for display
    display_cols = []
    if "run_id" in df.columns:
        display_cols.append("run_id")
    if "status" in df.columns:
        df["status_display"] = df["status"].apply(format_status)
        display_cols.append("status_display")
    if "started_at" in df.columns:
        display_cols.append("started_at")
    if "mode" in df.columns:
        display_cols.append("mode")
    if "language" in df.columns:
        display_cols.append("language")
    if "test_framework" in df.columns:
        display_cols.append("test_framework")

    if display_cols:
        st.dataframe(
            df[display_cols],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)

    st.caption(f"Showing {len(df)} of {len(runs)} runs")


def show_run_details(config: dict):
    """Show detailed run information."""
    st.header("🔍 Run Details")

    runs = load_runs(config, 100)
    if not runs:
        st.info("No runs recorded yet.")
        return

    run_options = {f"{r.get('run_id', 'N/A')} ({r.get('status', 'N/A')})": r.get('run_id') for r in runs}
    selected = st.selectbox("Select Run", list(run_options.keys()))

    if not selected:
        return

    run_id = run_options[selected]
    details = load_run_details(config, run_id)

    if not details:
        st.error(f"Run {run_id} not found")
        return

    run = details["run"]
    attempts = details["attempts"]

    # Run info
    st.subheader("Run Information")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Run ID", run.get("run_id", "N/A"))
        st.metric("Status", format_status(run.get("status", "N/A")))
        st.metric("Mode", run.get("mode", "N/A"))
    with col2:
        st.metric("Language", run.get("language", "N/A"))
        st.metric("Test Framework", run.get("test_framework", "N/A"))
        st.metric("Started", run.get("started_at", "N/A"))

    if run.get("error_summary"):
        st.error(f"Error: {run['error_summary']}")

    # Test output
    if run.get("test_output"):
        with st.expander("📄 Test Output (last 20KB)"):
            st.code(run["test_output"], language="text")

    if run.get("baseline_test_output"):
        with st.expander("📄 Baseline Test Output (last 20KB)"):
            st.code(run["baseline_test_output"], language="text")

    # Attempts
    if attempts:
        st.subheader("Repair Attempts")
        for att in attempts:
            with st.expander(f"Attempt {att.get('attempt_number', '?')} - {att.get('verification_status', 'N/A')}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Test Status", att.get("test_status", "N/A"))
                    st.metric("Verification", att.get("verification_status", "N/A"))
                with col2:
                    st.metric("Approval", att.get("approval_status", "N/A"))
                    st.metric("Apply Status", att.get("apply_status", "N/A"))

                if att.get("patch_summary"):
                    st.text(f"Patch: {att['patch_summary']}")

                if att.get("patch_diff"):
                    st.code(att["patch_diff"], language="diff")

    # Delivery
    if run.get("delivery_status"):
        st.subheader("Delivery")
        st.info(run["delivery_status"])
        if run.get("delivery_files"):
            st.text(f"Changed files: {run['delivery_files']}")
        if run.get("delivery_backup"):
            st.text(f"Backup: {run['delivery_backup']}")


def show_statistics(config: dict, storage: Storage):
    """Show statistics and charts."""
    st.header("📊 Statistics")

    runs = load_runs(config, 500)
    if not runs:
        st.info("No runs recorded yet.")
        return

    df = pd.DataFrame(runs)

    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    total = len(df)
    success = len(df[df["status"].str.upper() == "SUCCESS"]) if "status" in df.columns else 0
    failed = total - success
    success_rate = (success / total * 100) if total > 0 else 0

    with col1:
        st.metric("Total Runs", total)
    with col2:
        st.metric("Successful", success)
    with col3:
        st.metric("Failed", failed)
    with col4:
        st.metric("Success Rate", f"{success_rate:.1f}%")

    # Status distribution
    if "status" in df.columns:
        st.subheader("Status Distribution")
        status_counts = df["status"].str.upper().value_counts()
        st.bar_chart(status_counts)

    # Runs over time
    if "started_at" in df.columns:
        st.subheader("Runs Over Time")
        df["date"] = pd.to_datetime(df["started_at"], errors="coerce").dt.date
        daily = df.groupby("date").size().reset_index(name="count")
        st.line_chart(daily.set_index("date"))


if __name__ == "__main__":
    main()