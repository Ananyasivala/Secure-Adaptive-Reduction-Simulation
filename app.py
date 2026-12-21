import io
import contextlib
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import streamlit as st

import final_project as fp

SAVED = Path(__file__).parent / "saved"

st.set_page_config(page_title="Kyber HOCPA Simulation", layout="wide")

st.title("🛡️ Bounded Secure Adaptive Reduction on Masked Kyber")
st.write(
    "Higher-Order Correlation Power Analysis (HOCPA) against masked Kyber, "
    "comparing central, non-central, fixed secure and bounded adaptive reduction."
)

# ---------------------------------------------------------------- saved results
st.header("📊 Full results (50 trials per point, 5,000 traces)")
st.caption("Precomputed, so they load instantly.")
st.image(str(SAVED / "results.png"), use_container_width=True)
with st.expander("Console log of the full run"):
    st.code((SAVED / "run_output.txt").read_text(encoding="utf-8"), language="text")

# ---------------------------------------------------------------- quick live run
st.header("⚡ Run a quick live simulation")
st.caption("Small settings finish in seconds. The full run is too heavy for the free hosting tier.")

col1, col2 = st.columns(2)
trials = col1.slider("Trials per point", 5, 30, 10)
max_traces = col2.slider("Max power traces", 1000, 5000, 2000, step=500)

if st.button("🚀 Run quick simulation", type="primary"):
    fp.NUM_TRIALS = trials
    fp.NUM_TRACES = max_traces

    modes = [
        ("Central (no protection)", dict(mode="central")),
        ("Non-central", dict(mode="noncentral")),
        ("Fixed secure (λ = 0.5)", dict(mode="secure", fixed_lambda=fp.LAMBDA_FIXED)),
        ("Bounded adaptive", dict(mode="adaptive", adaptive=True)),
    ]
    progress = st.progress(0.0, text="Starting...")
    results, log = [], io.StringIO()

    with contextlib.redirect_stdout(log):
        for i, (name, kwargs) in enumerate(modes):
            progress.progress(i / len(modes), text=f"Running {name}...")
            results.append(fp.run_experiment(**kwargs))
        fp.plot_results(*results)
    progress.progress(1.0, text="Done")

    st.pyplot(plt.gcf())
    plt.close("all")

    st.subheader("Attack success rate at the largest trace count")
    st.table(
        {
            "Protection": [m[0] for m in modes],
            "Success rate": [f"{r[1][-1]:.0%}" for r in results],
        }
    )
    with st.expander("Console log"):
        st.code(log.getvalue(), language="text")
