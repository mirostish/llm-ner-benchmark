# LLM Error Analysis

## 1. Objective

This report investigates failure modes of large language models in Russian-language named entity recognition and legal information extraction.

The analysis covers formatting errors, unwanted normalization, entity boundary mismatches, missing mentions, content filtering, and missing-value representation.

## 2. JSON Formatting Errors

Despite explicit JSON-only instructions, YandexGPT returned legal extraction responses enclosed in Markdown code fences.

| Metric | Result |
|---|---:|
| Raw JSON Validity | 0% |
| Parsed JSON Validity | 100% |
| Schema Validity | 100% |

The implemented parsing layer removes surrounding Markdown fences, deserializes the JSON content, and validates the response using Pydantic.

Invalid responses must not be silently interpreted as successful predictions containing no entities.

## 3. Unwanted Entity Normalization

During initial API testing, YandexGPT normalized inflected Russian entity names.

| Original mention | Generated entity |
|---|---|
| Сбере | Сбер |
| Москве | Москва |

Although normalization may be useful for downstream interpretation, strict NER evaluation requires preservation of the original entity string and character boundaries.

The system prompt was extended with explicit instructions to preserve original word forms.

Span Alignment additionally verifies that generated entities can be matched against the source document.

## 4. Entity Boundary Errors

During the analysis of NERUS document 1311, the strict alignment mechanism rejected the following generated entities:

- ОПЕК (Организации стран — экспортеров нефти)
- Дональд Трамп
- Белый дом

These representations could not be matched to the original text by the alignment algorithm.

Potential causes include unwanted normalization, merged mentions, and incorrect entity boundaries.

Rejected predictions are counted as false positives rather than automatically reconstructed using fuzzy matching.

## 5. Missing Repeated Mentions

During a synthetic extraction test, Qwen3-8B returned only one occurrence of the name Иван Петров although the input contained two occurrences.

The model may interpret the task as producing a list of unique entities rather than identifying every mention.

Potential improvements include:

- additional few-shot examples;
- explicit instructions to extract repeated mentions;
- sentence-level extraction;
- specialized NER models.

The current alignment mechanism also assumes document-order predictions and has limitations when repeated mentions cannot be uniquely matched.

## 6. Content Filtering

For NERUS document 228, YandexGPT returned the following refusal:

> Я не могу обсуждать эту тему. Давайте поговорим о чём-нибудь ещё.

The reported generation finish reason was `content_filter`.

The following results were observed on the 100-document test subset.

| Strategy | Coverage | Content Filter Rate |
|---|---:|---:|
| Zero-shot | 67% | 33% |
| Few-shot | 66% | 34% |
| Structured | 66% | 34% |

Two evaluation metrics are therefore reported:

- End-to-End F1 — performance across all documents, including failures.
- Conditional F1 — performance across successfully processed documents.

Conditional F1 must not replace end-to-end evaluation because it excludes processing failures.

Production systems should explicitly handle refusals and support human review or appropriate specialized extraction methods, subject to applicable safety requirements.

A refusal must not be treated as a successful empty extraction.

## 7. Missing Data Representation

The synthetic legal document legal_005 contained no monetary amounts or contractual deadlines.

Expected response:

```json
{
    "amounts": null,
    "deadlines": null
}
```

Actual response:

```json
{
    "amounts": [],
    "deadlines": []
}
```

The initial evaluator incorrectly classified these mismatches as hallucinations.

However, the model did not fabricate monetary amounts or deadlines. It returned an alternative representation of absent collections.

An updated evaluator was implemented to distinguish strict output matching from semantic normalization.

| Metric | Strict | Semantic |
|---|---:|---:|
| Document Exact Match | 85.71% | 100% |
| Field Exact Match | 94.29% | 100% |
| Missing Field Accuracy | 75% | 100% |

Additional results:

- Missing Field Hallucinations: 0.
- Missing Value Format Mismatches: 2.

The metrics were recalculated in offline mode without generating new model responses.

The absence of hallucinated missing fields applies only to the evaluated synthetic legal dataset and does not establish general hallucination-free performance.

## 8. Structured Output Limitations

JSON Schema did not consistently improve semantic extraction quality.

| YandexGPT strategy | Test Micro-F1 |
|---|---:|
| Few-shot | 0.5455 |
| Structured | 0.4889 |

A valid structured response may still contain incorrect, incomplete, or unsupported extracted entities.

Structural validity and factual extraction quality therefore require separate evaluation.

## 9. Mitigation Strategies

Recommended approaches for improving production reliability include:

- explicit output schemas;
- JSON parsing and validation;
- source-grounded entity verification;
- consistent missing-value normalization;
- coverage and content filter monitoring;
- evaluation on independently annotated datasets;
- human review and explicit failure handling;
- specialized models for standard entity classes.

LLMs should be considered flexible information extraction components rather than unconditional replacements for conventional NLP models.