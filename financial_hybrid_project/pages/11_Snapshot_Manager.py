import streamlit as st
import pandas as pd
from io import BytesIO

from src.auth_manager import ensure_logged_in, is_admin
from src.db_manager import connect_db, get_usa_cpi_df, get_india_cpi_df, get_global_inflation_df, get_liquidity_df
from src.ui_theme import inject_global_css, kpi_card

# Inject global CSS theme
inject_global_css()

# --------------------------------------------
# AUTH
# --------------------------------------------
ensure_logged_in()

st.title("📦 Snapshot Manager")
st.caption("Save, restore, preview, and manage historical dataset snapshots.")

# --------------------------------------------
# LOAD SNAPSHOT TABLE
# --------------------------------------------
def load_snapshots():
    conn = connect_db()
    df = pd.read_sql("SELECT * FROM snapshots ORDER BY id DESC", conn)
    conn.close()
    return df

snapshots = load_snapshots()

# --------------------------------------------
# UI – SNAPSHOT TABLE
# --------------------------------------------
st.subheader("📁 Saved Snapshots")

if snapshots.empty:
    st.info("No snapshots saved yet.")
    st.stop()

st.dataframe(snapshots, use_container_width=True)

# Choose snapshot
snap_id = st.selectbox(
    "Select Snapshot to Manage:",
    snapshots["id"].tolist()
)

selected_snapshot = snapshots[snapshots["id"] == snap_id].iloc[0]

st.markdown("---")

st.subheader(f"📄 Snapshot Details — ID {snap_id}")
st.write(selected_snapshot)

# --------------------------------------------
# LOAD SNAPSHOT DATA
# --------------------------------------------
def load_snapshot_data(snapshot):
    dataset = snapshot["dataset"]

    if dataset == "usa_cpi":
        return get_usa_cpi_df()
    elif dataset == "india_cpi":
        return get_india_cpi_df()
    elif dataset == "global_inflation":
        return get_global_inflation_df()
    elif dataset == "liquidity":
        return get_liquidity_df()
    else:
        return pd.DataFrame()

snapshot_df = load_snapshot_data(selected_snapshot)

st.subheader("📊 Snapshot Data Preview")
st.dataframe(snapshot_df, use_container_width=True)

# --------------------------------------------
# EXPORT SNAPSHOT
# --------------------------------------------
with st.expander("📤 Export Snapshot"):

    c1, c2 = st.columns(2)

    # CSV Export
    with c1:
        csv = snapshot_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download CSV",
            csv,
            file_name=f"snapshot_{snap_id}.csv",
            mime="text/csv"
        )

    # Excel Export
    with c2:
        buffer = BytesIO()
        snapshot_df.to_excel(buffer, index=False, sheet_name="Snapshot")
        buffer.seek(0)

        st.download_button(
            "Download Excel",
            buffer,
            file_name=f"snapshot_{snap_id}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

# --------------------------------------------
# RESTORE SNAPSHOT (ADMIN ONLY)
# --------------------------------------------
st.markdown("---")
st.subheader("♻ Restore Snapshot")

if not is_admin():
    st.warning("Only admins can restore snapshots.")
else:
    if st.button("Restore This Snapshot", type="primary"):

        dataset = selected_snapshot["dataset"]
        conn = connect_db()
        cur = conn.cursor()

        # Clear and restore correct table
        if dataset == "usa_cpi":
            cur.execute("DELETE FROM usa_cpi")
            snapshot_df.to_sql("usa_cpi", conn, if_exists="append", index=False)

        elif dataset == "india_cpi":
            cur.execute("DELETE FROM india_cpi")
            snapshot_df.to_sql("india_cpi", conn, if_exists="append", index=False)

        elif dataset == "global_inflation":
            cur.execute("DELETE FROM global_inflation")
            snapshot_df.to_sql("global_inflation", conn, if_exists="append", index=False)

        elif dataset == "liquidity":
            cur.execute("DELETE FROM liquidity")
            snapshot_df.to_sql("liquidity", conn, if_exists="append", index=False)

        conn.commit()
        conn.close()

        st.success(f"Snapshot {snap_id} restored successfully!")

# --------------------------------------------
# DELETE SNAPSHOT
# --------------------------------------------
st.markdown("---")
st.subheader("🗑 Delete Snapshot")

if is_admin():
    if st.button("Delete This Snapshot", type="secondary"):
        conn = connect_db()
        cur = conn.cursor()
        cur.execute("DELETE FROM snapshots WHERE id = ?", (snap_id,))
        conn.commit()
        conn.close()

        st.success(f"Snapshot {snap_id} deleted.")
        st.rerun()

else:
    st.info("Only admins can delete snapshots.")
