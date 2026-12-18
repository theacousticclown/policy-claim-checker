# Policy Claim Checker

A small deterministic Python tool that checks each sentence in an AI answer against a reference policy document.

## Run locally

Requires Python 3.8+.

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m policy_checker.cli --reference examples/policy.txt --answer examples/mixed_answer.txt
python app.py
```

Open http://localhost:10000 for the browser UI.

## How it works

The checker tokenizes the reference and each answer sentence, removes common stopwords, and computes lexical overlap:

- **supported**: 70% or more of claim terms appear in the reference.
- **partially_supported**: 30% to 69% overlap.
- **unsupported**: less than 30% overlap.

Each result includes the claim, verdict, overlap score, and matched terms.

## API

`POST /api/check`

Request JSON:

```json
{"reference": "Reference policy text", "answer": "Claim one. Claim two."}
```

The response contains a `results` array with one verdict per claim.

`GET /health` returns `{"status":"ok"}`.

## Example cases

- `examples/supported_answer.txt`: claims reflected in the policy.
- `examples/unsupported_answer.txt`: claims not found in the policy.
- `examples/mixed_answer.txt`: includes aligned claims and an invented promise.

## Design choices and limitations

This is a transparent lexical baseline, not a semantic entailment model. It does not reliably understand paraphrases, negation, conditions, or whether two sentences mean the same thing. It can miss equivalent wording and over-credit a sentence that repeats policy keywords while reversing their meaning. The overlap score is a heuristic, not proof of factual support.

A production system should add contradiction detection, broader labelled evaluation data, and human review for uncertain cases.

## Deploy on Render

The included `render.yaml` defines a Python web service. In Render, choose **New + → Blueprint**, select this repository, review the planned service, and apply it. The service uses the `/health` endpoint for health checks.
