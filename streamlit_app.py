"""Streamlit interface for the Policy Claim Checker."""
from pathlib import Path

import streamlit as st

from policy_checker.checker import check_answer

BASE_DIR = Path(__file__).resolve().parent

st.set_page_config(
    page_title="Policy Claim Checker",
    page_icon="🔎",
    layout="wide",
)

st.title("🔎 Policy Claim Checker")
st.caption(
    "Compare an AI-generated answer with a reference policy and inspect "
    "the lexical evidence behind each claim."
)

with st.sidebar:
    st.header("Try an example")
    example_names = {
        "Mixed answer": "mixed_answer.txt",
        "Supported claims": "supported_answer.txt",
        "Unsupported claims": "unsupported_answer.txt",
    }
    selected_example = st.selectbox("Load an example answer", list(example_names))
    load_example = st.button("Load example", use_container_width=True)
    st.divider()
    st.markdown(
        "**Verdict thresholds**\n"
        "- Supported: 70%+ overlap\n"
        "- Partially supported: 30–69%\n"
        "- Unsupported: below 30%"
    )

default_policy = (BASE_DIR / "examples" / "policy.txt").read_text(encoding="utf-8")
default_answer = (BASE_DIR / "examples" / "mixed_answer.txt").read_text(encoding="utf-8")

if "reference_text" not in st.session_state:
    st.session_state.reference_text = default_policy
if "answer_text" not in st.session_state:
    st.session_state.answer_text = default_answer

if load_example:
    example_path = BASE_DIR / "examples" / example_names[selected_example]
    st.session_state.answer_text = example_path.read_text(encoding="utf-8")

left, right = st.columns(2)
with left:
    st.subheader("Reference policy")
    st.text_area(
        "Paste the source policy or reference text",
        key="reference_text",
        height=300,
        label_visibility="collapsed",
    )
with right:
    st.subheader("AI-generated answer")
    st.text_area(
        "Paste the answer to verify",
        key="answer_text",
        height=300,
        label_visibility="collapsed",
    )

if st.button("Check answer", type="primary", use_container_width=True):
    if not st.session_state.reference_text.strip() or not st.session_state.answer_text.strip():
        st.error("Please provide both a reference policy and an answer.")
    else:
        st.session_state.check_results = check_answer(
            st.session_state.reference_text,
            st.session_state.answer_text,
        )

if "check_results" in st.session_state:
    results = st.session_state.check_results
    st.divider()
    st.subheader("Claim-by-claim results")

    counts = {
        "Supported": sum(r["verdict"] == "supported" for r in results),
        "Partially supported": sum(r["verdict"] == "partially_supported" for r in results),
        "Unsupported": sum(r["verdict"] == "unsupported" for r in results),
    }
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total claims", len(results))
    c2.metric("Supported", counts["Supported"])
    c3.metric("Partially supported", counts["Partially supported"])
    c4.metric("Unsupported", counts["Unsupported"])

    for index, result in enumerate(results, start=1):
        verdict = result["verdict"]
        label = verdict.replace("_", " ").title()
        with st.container(border=True):
            heading, score = st.columns([4, 1])
            heading.markdown(f"**Claim {index} · {label}**")
            score.metric("Overlap", f'{result["overlap"]:.0%}')
            st.write(result["claim"])
            terms = result["matched_terms"]
            st.caption("Matched terms: " + (", ".join(terms) if terms else "None"))

    st.warning(
        "This tool uses keyword overlap, not semantic entailment. It may miss "
        "paraphrases and contradictions, so treat its verdicts as a first-pass "
        "signal rather than proof that a claim is true."
    )
