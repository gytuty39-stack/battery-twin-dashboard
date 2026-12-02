"""Battery digital twin: results dashboard (Streamlit).

Reads the saved result files in ./results and shows them as pages.
Run locally:  streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent / "results"

st.set_page_config(page_title="Battery digital twin: results", layout="wide")


def read_csv(rel, **kw):
    p = ROOT / rel
    if not p.exists():
        st.warning(f"Missing file: {rel}")
        return None
    return pd.read_csv(p, **kw)


def show_table(rel, title=None, **kw):
    df = read_csv(rel, **kw)
    if df is not None:
        if title:
            st.markdown(f"**{title}**")
        st.dataframe(df, use_container_width=True, hide_index=True)


def show_image(rel, caption):
    p = ROOT / rel
    if p.exists():
        st.image(str(p), caption=caption, use_container_width=True)
    else:
        st.warning(f"Missing figure: {rel}")


PAGES = [
    "Overview",
    "Battery explorer",
    "SOH estimation",
    "RUL and digital twin",
    "Conformal intervals",
    "MIT/Stanford (124 cells)",
    "Cloud layer",
    "Limitations",
]
page = st.sidebar.radio("Page", PAGES)
st.sidebar.caption("Results of the cloud-based digital twin project. Laboratory datasets: NASA PCoE, CALCE, MIT/Stanford.")

if page == "Overview":
    st.title("Cloud-based digital twin for Li-ion battery SOH and RUL")
    st.write(
        "Machine-learning models estimate state of health (SOH) and predict remaining useful life (RUL). "
        "A Kalman-filter digital twin tracks both, and a cloud layer (HTTPS API, MySQL, dashboard) serves them."
    )
    mit = read_csv("final/table3_mit.csv", index_col=0)
    rul = read_csv("final/table2_rul.csv", index_col=0)
    lat = read_csv("phase5_cloud_real/latency_real.csv")
    c1, c2, c3, c4 = st.columns(4)
    if mit is not None:
        soh = mit[(mit.task == "SOH (%)") & (mit.features == "sensors_relative")].set_index("protocol")["MAE"]
        c1.metric("SOH MAE, MIT pooled", f"{soh['pooled_5fold']:.2f} %")
        c2.metric("SOH MAE, MIT leave-batch-out", f"{soh['leave_batch_out']:.2f} %")
    if rul is not None:
        c = rul[rul.dataset == "CALCE"].set_index("model")["MAE_cycles"]
        tw = [m for m in c.index if "twin" in m.lower()]
        if "RandomForest" in c.index and tw:
            c3.metric("CALCE RUL MAE: forest to twin", f"{c['RandomForest']:.0f} to {c[tw[0]]:.0f} cycles")
    if lat is not None:
        c4.metric("Mean insert latency", f"{lat['latency_ms'].mean():.0f} ms")
    show_image("final/fig1_soh_honest.png", "SOH error without capacity-proxy features (lower is better)")
    st.info("Capacity-based features leak the label (R2 = 1.0 on CALCE) and are excluded from all headline results.")

elif page == "Battery explorer":
    st.header("Battery explorer")
    st.write(
        "Pick a battery and a cycle. The page shows the SOH and RUL predicted by the models "
        "for that battery (held out of training) next to the true values."
    )
    frames = []
    api = ROOT / "phase5_cloud_api" / "api_stream_results.csv"
    if api.exists():
        frames.append(pd.read_csv(api)[["cell", "cycle", "true_soh", "soh_ml", "soh_twin", "true_rul", "rul"]])
    allf = ROOT / "predictions_all.csv"
    if allf.exists():
        frames.append(pd.read_csv(allf)[["cell", "cycle", "true_soh", "soh_ml", "soh_twin", "true_rul", "rul"]])
    pred_dir = ROOT / "predictions"
    if pred_dir.exists():
        for f in sorted(pred_dir.glob("*.csv")):
            d = pd.read_csv(f)
            if "cell" not in d.columns:
                d["cell"] = f.stem
            frames.append(d[["cell", "cycle", "true_soh", "soh_ml", "soh_twin", "true_rul", "rul"]])
    if not frames:
        st.warning("No per-cycle predictions found in results/.")
        st.stop()
    data = pd.concat(frames, ignore_index=True).drop_duplicates(["cell", "cycle"], keep="last")
    cells = sorted(data["cell"].unique())
    cell = st.selectbox("Battery", cells)
    d = data[data["cell"] == cell].sort_values("cycle").reset_index(drop=True)
    cyc = st.select_slider("Cycle", options=[int(x) for x in d["cycle"]])
    row = d[d["cycle"] == cyc].iloc[0]
    has_twin = d["soh_twin"].notna().any()
    a, b, c, e = st.columns(4)
    a.metric("True SOH", f"{row.true_soh * 100:.1f} %")
    b.metric("ML SOH", f"{row.soh_ml * 100:.1f} %", f"{(row.soh_ml - row.true_soh) * 100:+.2f} pts", delta_color="off")
    if has_twin:
        c.metric("Twin SOH (Kalman)", f"{row.soh_twin * 100:.1f} %", f"{(row.soh_twin - row.true_soh) * 100:+.2f} pts", delta_color="off")
    else:
        c.metric("Twin SOH (Kalman)", "n/a", "no twin on this dataset", delta_color="off")
    e.metric("Predicted RUL", f"{row.rul:.0f} cycles", f"true {row.true_rul:.0f}", delta_color="off")
    plot = d.set_index("cycle")
    st.markdown("**SOH over the cycles**")
    soh_cols = ["true_soh", "soh_ml"] + (["soh_twin"] if has_twin else [])
    st.line_chart((plot[soh_cols] * 100), y_label="SOH (%)")
    st.markdown("**RUL over the cycles**")
    st.line_chart(plot[["true_rul", "rul"]], y_label="remaining cycles")
    mae_soh = (d.soh_ml - d.true_soh).abs().mean() * 100
    mae_rul = (d.rul - d.true_rul).abs().mean()
    st.caption(f"Whole battery: SOH MAE {mae_soh:.2f} %, RUL MAE {mae_rul:.1f} cycles. "
               f"Batteries available here: {len(cells)}.")
    st.dataframe(d, use_container_width=True, hide_index=True)

elif page == "SOH estimation":
    st.header("SOH estimation")
    st.write("Leave-one-battery-out on NASA and CALCE. 'All features' contains capacity proxies and is shown only to expose leakage.")
    show_table("final/table1_soh_mae_percent.csv", "SOH MAE (% of nominal capacity)")
    show_table("final/table1_soh_r2.csv", "SOH R2")
    show_image("phase2_ablation/ablation_rmse.png", "RMSE by feature set")
    show_image("phase1/phase1_predictions.png", "Predicted against true SOH on a held-out battery")

elif page == "RUL and digital twin":
    st.header("RUL and digital twin")
    show_table("final/table2_rul.csv", "RUL on NASA and CALCE", index_col=0)
    show_image("final/fig2_rul_calce.png", "CALCE: RUL error, ML models against the Kalman twin v2")
    show_image("phase4_twin_v2/twin_v2_rul.png", "Twin v2: true and estimated RUL, four CALCE cells")
    show_table("phase4_twin_v2/twin_v2_results.csv", "Twin v2 per cell")
    show_image("phase3_rul/rul_with_uncertainty.png", "Quantile-regression RUL with 90% interval")

elif page == "Conformal intervals":
    st.header("Split-conformal RUL intervals (target coverage 0.90)")
    show_table("final/table4_conformal.csv", "Coverage, width and error")
    show_image("phase3_rul_conformal/rul_conformal.png", "90% conformal intervals: NASA B0005 and CALCE CS2_35")
    st.caption("CALCE without the age feature reaches the target; NASA under-covers with only three batteries.")

elif page == "MIT/Stanford (124 cells)":
    st.header("MIT/Stanford fast-charging dataset, 124 cells")
    show_table("final/table3_mit.csv", "Pooled 5-fold against leave-batch-out", index_col=0)
    show_image("phase6_mit/mit_124_scatter.png", "Predicted against true SOH and RUL, leave-cells-out")
    show_table("final/table3b_mit_twin.csv", "RUL with the Kalman twin (leave-batch-out)", index_col=0)
    show_image("phase6_mit/mit_twin_example.png", "Example cell from a held-out batch: true, ML and twin")
    show_image("phase6_mit/mit_soh_curves.png", "SOH curves")

elif page == "Cloud layer":
    st.header("Cloud layer: real-network latency")
    lat = read_csv("phase5_cloud_real/latency_real.csv")
    if lat is not None:
        s = lat["latency_ms"]
        a, b, c, d = st.columns(4)
        a.metric("Mean", f"{s.mean():.1f} ms")
        b.metric("Median", f"{s.median():.1f} ms")
        c.metric("p95", f"{s.quantile(0.95):.1f} ms")
        d.metric("Max", f"{s.max():.1f} ms")
        st.line_chart(s, y_label="latency (ms)", x_label="request #")
    show_image("phase5_cloud_real/latency_real.png", "Colab to hosted MySQL insert, 50 sequential requests")
    st.caption("One client, sequential requests, send and store only (no model inference), free shared hosting.")

else:
    st.header("Limitations")
    st.markdown(
        "- Laboratory data, not a deployed renewable-energy system.\n"
        "- MIT cells are LFP/graphite; NASA and CALCE are LCO. No transfer between chemistries is claimed.\n"
        "- Only three NASA batteries and four CALCE cells.\n"
        "- RUL across MIT batches is weak (MAE 228 cycles, R2 0.15); the twin does not help there.\n"
        "- No multi-seed mean and standard deviation yet.\n"
        "- Latency: one client, free shared hosting, send and store only."
    )
