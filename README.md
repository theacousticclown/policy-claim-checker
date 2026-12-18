# Policy Claim Checker

A deterministic Python tool with a Streamlit interface that checks each sentence in an AI answer against a reference policy document.

## Run locally

Requires Python 3.8+.

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Run the tests:

```bash
python -m unittest discover -s tests -v
```

The original Flask interface and JSON API are also available:

```bash
python app.py
```

## How it works

The checker tokenizes the reference and each answer sentence, removes common stopwords, and computes lexical overlap:

- **supported**: 70% or more of claim terms appear in the reference.
- **partially_supported**: 30% to 69% overlap.
- **unsupported**: less than 30% overlap.

Each result includes the claim, verdict, overlap score, and matched terms.

## Examples

- `examples/supported_answer.txt`: claims reflected in the policy.
- `examples/unsupported_answer.txt`: claims not found in the policy.
- `examples/mixed_answer.txt`: includes aligned claims and an invented promise.

## Design choices and limitations

This is a transparent lexical baseline, not a semantic entailment model. It does not reliably understand paraphrases, negation, conditions, or whether two sentences mean the same thing. It can miss equivalent wording and over-credit a sentence that repeats policy keywords while reversing their meaning. The overlap score is a heuristic, not proof of factual support.

A production system should add contradiction detection, broader labelled evaluation data, and human review for uncertain cases.

## Deploy free with Streamlit Community Cloud

1. Open [Streamlit Community Cloud](https://share.streamlit.io/).
2. Sign in with GitHub and authorize access to this repository.
3. Select **Create app**.
4. Choose repository `theacousticclown/policy-claim-checker`, branch `main`, and main file path `streamlit_app.py`.
5. Select **Deploy**. Streamlit installs the packages listed in `requirements.txt`.

The app is configured to run from the repository root. No secrets or environment variables are required.
