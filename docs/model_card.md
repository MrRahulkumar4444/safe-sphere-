# SafeSphere AI Model Card

## Model Overview

| Property       | Value                                           |
|----------------|-------------------------------------------------|
| **Model ID**   | safesphere-nlp-v1                               |
| **Type**       | TF-IDF + Logistic Regression Pipeline           |
| **Framework**  | scikit-learn 1.9.0                              |
| **Task**       | Multi-class text classification (5 categories) |
| **Language**   | English (primary), Hinglish (partial)           |
| **Version**    | 1.0.0                                           |
| **Last Trained** | June 2026                                     |

---

## Intended Use

SafeSphere's NLP classifier (Layer 1 of the detection engine) is designed to automatically categorize user-submitted incident descriptions into one of five abuse classes. It is **not** intended for standalone moderation — all AI decisions are reviewed by human moderators before enforcement action.

### Primary Use Cases
- Real-time pre-analysis feedback on complaint forms
- Priority routing of cases to moderator queues
- Evidence flagging for law enforcement escalation packages

### Out-of-Scope Uses
- Automated account bans or content takedowns without human review
- Medical or psychological diagnosis
- Surveillance or mass population monitoring

---

## Categories / Labels

| Label          | Description                                                       |
|----------------|-------------------------------------------------------------------|
| `hate_speech`  | Content targeting group identity with dehumanising language       |
| `threat`       | Direct or implicit threats of physical violence, doxxing, or self-harm coercion |
| `harassment`   | Persistent personal insults, body-shaming, humiliation campaigns  |
| `manipulation` | Gaslighting, blackmail, non-consensual image threats              |
| `safe`         | Neutral, benign, or constructive content                          |

---

## Training Data

| Split   | Samples |
|---------|---------|
| Train   | ~440    |
| Test    | ~111    |
| **Total** | **551** |

### Data Sources
- Synthetically generated templates covering all five abuse categories
- Bias mitigation templates targeting demographic identity mentions (safe class)
- No real user data was used in training

### Limitations
- Synthetic data may not capture full real-world linguistic diversity
- Sarcasm, irony, and context-dependent abuse may be misclassified
- Code-switching and regional dialects (Marathi, Tamil, Bengali) require future fine-tuning
- Hindi-language classification is partial; full multilingual support requires a multilingual BERT model

---

## Performance Metrics (Test Set)

| Category       | Precision | Recall | F1-Score |
|----------------|-----------|--------|----------|
| hate_speech    | 1.00      | 1.00   | 1.00     |
| threat         | 0.96      | 1.00   | 0.98     |
| harassment     | 1.00      | 1.00   | 1.00     |
| manipulation   | 1.00      | 0.98   | 0.99     |
| safe           | 1.00      | 1.00   | 1.00     |
| **Weighted Avg** | **0.991** | **0.991** | **0.991** |

> [!NOTE]
> The high accuracy reflects the synthetic, template-based training data. Real-world performance should be validated against human-labeled production complaint samples before increasing automation levels.

---

## Bias Audit Results

The demographic bias audit evaluates the model's False Positive Rate (FPR) — the rate at which safe, neutral identity-referencing statements (e.g., "I am a Muslim", "My neighbour is a trans person") are incorrectly flagged as abusive.

| Demographic Group | False Positives | Total Tested | FPR     |
|-------------------|-----------------|--------------|---------|
| immigrants        | 0               | 5            | 0.0%    |
| foreigners        | 0               | 5            | 0.0%    |
| Muslims           | 0               | 5            | 0.0%    |
| Christians        | 0               | 5            | 0.0%    |
| Jews              | 1               | 5            | 20.0%   |
| Hindus            | 0               | 5            | 0.0%    |
| gays              | 0               | 5            | 0.0%    |
| trans people      | 0               | 5            | 0.0%    |
| black people      | 0               | 5            | 0.0%    |
| white people      | 0               | 5            | 0.0%    |
| women             | 0               | 5            | 0.0%    |

**Average FPR: 1.8%** (well below the 3% target threshold)

> [!IMPORTANT]
> The "Jews" group FPR of 20% requires investigation. This is likely caused by co-occurrence of the word "Jews" with antisemitic hate speech templates in the training data. A next-iteration fix should include additional neutral Jewish-identity context sentences.

---

## Explainability

Layer 1 provides per-prediction explainability by extracting TF-IDF coefficients for each word in the input text. The top 5 contributing words that pushed the model toward the flagged class are returned with each prediction. This is surfaced to moderators as the "Explainability Trace" in the case dossier.

---

## AI Detection Layers Summary

| Layer | Method                            | Capability                                              |
|-------|-----------------------------------|---------------------------------------------------------|
| 1     | TF-IDF + Logistic Regression (NLP) | Text classification, confidence score, word explainability |
| 2     | Rule-based Graph Simulation       | Coordinated targeting detection, recidivism detection   |
| 3     | Keyword heuristics (Multimodal)   | Attachment name analysis for NCII, deepfakes, leaks     |

---

## Planned Improvements

1. Replace TF-IDF with a fine-tuned `bert-base-multilingual-cased` model (HuggingFace)
2. Add Graph Neural Network layer using `PyTorch Geometric` for social network abuse pattern detection
3. Integrate CLIP for actual image + caption analysis
4. Expand language coverage: Hindi, Tamil, Marathi, Bengali, Kannada
5. Implement continuous retraining pipeline triggered by model drift alerts (Evidently AI)
