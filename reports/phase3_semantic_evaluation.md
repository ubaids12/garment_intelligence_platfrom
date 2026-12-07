# Phase 3 Semantic NLP Evaluation

## Setup

- Embedding model: `sentence-transformers/all-MiniLM-L6-v2`
- Runtime: local CPU inference using Sentence-Transformers
- Attribute matching: cosine similarity against one description per attribute
- Match threshold: `0.30`
- Dataset: 24 manually labeled examples, six primary examples for each of fit,
  fabric, comfort, and design
- Baseline: existing keyword-based `extract_attributes`
- Metric: micro-averaged precision, recall, and F1 over all attribute labels

## Results

| Method | Precision | Recall | F1 |
|---|---:|---:|---:|
| Keyword baseline | 0.9231 | 0.5000 | 0.6486 |
| Semantic matcher (`0.30`) | 0.6897 | 0.8333 | 0.7547 |

On this evaluation set, semantic matching improves F1 by 0.1061 and recall by
0.3333. It also lowers precision by 0.2334, meaning it returns more extra
attribute labels. A threshold sweep from `0.30` through `0.65` found the best F1
at `0.30`; at `0.35`, F1 was `0.7000`.

The phrase “I can barely move my arms in this shirt.” has no keyword-extracted
attributes, while semantic matching identifies `fit` with cosine similarity
`0.4874`.

Reproduce the metrics from the project root with:

```powershell
.\venv\Scripts\python.exe -m src.nlp.evaluate_semantic
```

## Limitations

- The examples are a small, manually labeled development set, not an
  independent test set; threshold selection on this set makes the reported
  scores optimistic.
- Each example has one primary label. Real feedback can legitimately concern
  several attributes, so some apparent extra matches may be valid secondary
  labels.
- Descriptions and a single global threshold do not fully disambiguate related
  concepts such as fit and comfort. The keyword result remains available in a
  separate `extracted_attributes` field for comparison.
- K-Means clustering is run per uploaded CSV, with a deterministic,
  automatically selected cluster count. Cluster IDs are local to that upload,
  not persistent topic identities. For fewer than three reviews, cluster IDs
  are omitted because a useful grouping is not supported by such a small batch.
- The model is downloaded from Hugging Face on first use and cached under
  `models/`. Review embeddings and inference run locally; review text is not
  sent to a hosted model API. An unavailable model produces an explicit
  service-unavailable response.
