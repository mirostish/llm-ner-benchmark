# Named Entity Recognition with Large Language Models

## 1. Project Objective

The objective of this project is to develop and evaluate a pipeline for extracting named entities and structured information from Russian-language documents using the YandexGPT API.

The project additionally investigates the effectiveness of prompt engineering, structured output generation, response validation, and conventional NER models compared with large language models.

## 2. Technology Stack

- Python 3.11
- YandexGPT 5.1 API
- Ollama / Qwen3-8B
- Natasha / NewsNERTagger
- Requests
- Pydantic
- Pandas
- Matplotlib
- Seaborn
- Pytest
- Git and GitHub

Local Qwen3-8B inference was performed on an NVIDIA GeForce RTX 4070 Laptop GPU with 8 GB of VRAM.

## 3. Dataset Preparation

### 3.1. NERUS

The Russian-language NERUS corpus was used to benchmark named entity recognition performance.

The first 2,000 documents were considered, with 1,995 documents remaining eligible after filtering by document length.

Two non-overlapping subsets were created using a fixed random seed.

| Parameter | Development | Test |
|---|---:|---:|
| Documents | 20 | 100 |
| Named entities | 220 | 1356 |
| PER | 58 | 434 |
| ORG | 70 | 428 |
| LOC | 92 | 494 |

Supported entity classes:

- PER — persons;
- ORG — organizations;
- LOC — locations.

BIO annotations were converted into character-level spans containing start offsets, end offsets, and entity labels.

No annotation conversion errors were detected during dataset preparation.

### 3.2. Legal Information Extraction

A separate synthetic dataset of seven legal documents was prepared to evaluate domain-specific information extraction.

| Document ID | Document type or scenario |
|---|---|
| legal_001 | Supply agreement |
| legal_002 | Lease agreement |
| legal_003 | Service agreement |
| legal_004 | Non-disclosure agreement |
| legal_005 | Missing information |
| legal_006 | Simulated OCR noise |
| legal_007 | Multiple currencies |

The target information includes:

- contracting parties;
- company names;
- taxpayer identification numbers (INN);
- tax registration reason codes (KPP);
- signing dates;
- contract expiration dates;
- monetary amounts and currencies;
- contractual deadlines.

The dataset and reference annotations are available in [documents.json](../data/legal/documents.json).

### 3.3. Text Preprocessing

A character-based truncation mechanism limits input documents to 3,500 characters while preserving word boundaries whenever possible.

A truncation flag is returned to indicate potential information loss.

Character-based truncation is an approximation and does not replace model-specific token counting.

All seven legal documents were processed without truncation. Additional unit tests verify the behavior of the preprocessing component on long documents.

## 4. System Architecture

The extraction pipeline consists of the following stages:

1. Document loading and preprocessing.
2. System and user prompt construction.
3. Cloud-based or local model inference.
4. Response cleaning and JSON parsing.
5. Output schema validation.
6. Entity span alignment.
7. Evaluation and metric calculation.
8. Report generation and visualization.

Separate API clients provide a unified inference interface for YandexGPT and Ollama.

Natasha NewsNERTagger is used as the conventional NER baseline.

## 5. Prompt Engineering

Three prompting configurations were evaluated with YandexGPT.

### Zero-shot

The model receives task instructions, supported entity classes, and JSON formatting requirements without demonstration examples.

### Few-shot

The system prompt is extended with examples of correct entity extraction.

The examples emphasize original word forms, repeated mentions, and documents without target entities.

### Structured Output

JSON Schema is additionally provided to constrain the response structure.

A generation temperature of 0.1 is used to reduce response variability.

The original prompts are stored in the [prompts](../prompts/) directory.

Prompt construction is implemented in [prompt_builder.py](../src/prompt_builder.py).

Complete system and user prompt examples are available in [prompt_examples.md](prompt_examples.md).

## 6. Response Parsing and Validation

YandexGPT occasionally returns responses enclosed in Markdown code fences despite instructions to produce JSON exclusively.

The pipeline implements:

- Markdown fence removal;
- JSON deserialization;
- Pydantic schema validation;
- parsing error handling;
- rejected entity tracking;
- raw response preservation for error analysis.

For conventional NER evaluation, the Span Alignment component maps extracted entity strings to character offsets in the original document.

Entities that cannot be aligned are counted as incorrect predictions.

## 7. Evaluation Methodology

The NER benchmark uses the following metrics:

- Precision;
- Recall;
- Micro-F1;
- Macro-F1;
- per-class F1;
- Document Exact Match;
- Coverage;
- Content Filter Rate;
- JSON Validity;
- Schema Validity;
- Mean Latency.

Entity correctness requires exact character-span and entity-label matching.

Conditional F1 is additionally calculated over successfully processed documents.

The legal information extraction benchmark uses:

- Strict Document Exact Match;
- Semantic Document Exact Match;
- Strict Field Exact Match;
- Semantic Field Exact Match;
- Missing Field Accuracy;
- Missing Field Hallucinations;
- Missing Value Format Mismatches.

Semantic matching in this project is limited to equivalent representations of absent collections. It is not a general-purpose semantic similarity metric.

## 8. NERUS Benchmark Results

### 8.1. Development Set

| Model | Strategy | Micro-F1 | Conditional F1 | Coverage |
|---|---|---:|---:|---:|
| Natasha | Classic NER | 0.9682 | 0.9682 | 100% |
| YandexGPT | Zero-shot | 0.5543 | 0.7266 | 75% |
| YandexGPT | Few-shot | 0.6398 | 0.8409 | 75% |
| YandexGPT | Structured | 0.6459 | 0.8444 | 75% |
| Qwen3-8B | Structured | 0.4979 | 0.5066 | 95% |

### 8.2. Test Set

| Model | Strategy | Precision | Recall | F1 |
|---|---|---:|---:|---:|
| Natasha | Classic NER | 0.9522 | 0.9550 | 0.9536 |
| YandexGPT | Zero-shot | 0.7055 | 0.3569 | 0.4740 |
| YandexGPT | Few-shot | 0.8207 | 0.4086 | 0.5455 |
| YandexGPT | Structured | 0.7341 | 0.3665 | 0.4889 |
| Qwen3-8B | Structured | 0.4873 | 0.4233 | 0.4530 |

![Precision, Recall and F1](figures/precision_recall_f1.png)

### 8.3. Coverage and Conditional F1

| Model | Strategy | Coverage | Filter Rate | Conditional F1 |
|---|---|---:|---:|---:|
| Natasha | Classic NER | 100% | 0% | 0.9536 |
| YandexGPT | Zero-shot | 67% | 33% | 0.6549 |
| YandexGPT | Few-shot | 66% | 34% | 0.7636 |
| YandexGPT | Structured | 66% | 34% | 0.6841 |
| Qwen3-8B | Structured | 100% | 0% | 0.4530 |

![Model comparison](figures/model_comparison.png)

![Coverage comparison](figures/coverage_comparison.png)

High conditional performance does not compensate for document processing failures.

End-to-end F1 is therefore the primary metric for overall model comparison.

### 8.4. Development vs Test Performance

![Development vs Test](figures/dev_vs_test.png)

Few-shot prompting outperformed zero-shot prompting on both datasets.

Structured output generation did not consistently improve entity extraction quality on the test set.

### 8.5. Inference Latency

| Model | Strategy | Mean latency |
|---|---|---:|
| Natasha | Classic NER | 0.0142 s |
| YandexGPT | Zero-shot | 0.6698 s |
| YandexGPT | Few-shot | 0.6960 s |
| YandexGPT | Structured | 0.7179 s |
| Qwen3-8B | Structured | 7.0894 s |

![Latency comparison](figures/latency_comparison.png)

These measurements reflect the specific model configurations, hardware, and network conditions used in this experiment.

They should not be interpreted as a universal comparison of computational efficiency.

The complete benchmark results are available in [benchmark_summary.csv](benchmark_summary.csv).

## 9. Legal Information Extraction Results

### 9.1. Overall Performance

| Metric | Result |
|---|---:|
| Documents | 7 |
| Strict Document Exact Match | 85.71% |
| Semantic Document Exact Match | 100% |
| Strict Field Exact Match | 94.29% |
| Semantic Field Exact Match | 100% |
| Strict Missing Field Accuracy | 75% |
| Semantic Missing Field Accuracy | 100% |
| Missing Field Hallucinations | 0 |
| Missing Value Format Mismatches | 2 |
| Mean Latency | 0.8673 s |
| Total Tokens | 5673 |

### 9.2. Per-field Accuracy

| Field | Strict Accuracy | Semantic Accuracy |
|---|---:|---:|
| Parties | 100% | 100% |
| Signing date | 100% | 100% |
| Contract expiration date | 100% | 100% |
| Monetary amounts | 85.71% | 100% |
| Contractual deadlines | 85.71% | 100% |

![Legal extraction accuracy](figures/legal_accuracy.png)

These results demonstrate the feasibility of the implemented approach on the synthetic dataset.

They do not establish equivalent performance on arbitrary real-world legal documents.

### 9.3. JSON Parsing Reliability

| Metric | Result |
|---|---:|
| Raw JSON Validity | 0% |
| Parsed JSON Validity | 100% |
| Schema Validity | 100% |

![Legal JSON validity](figures/legal_json_validity.png)

The experiment demonstrates the importance of response parsing and validation even when the model is explicitly instructed to return valid JSON.

## 10. Extraction Examples

Actual extraction results for all seven legal documents are available in [extraction_examples.md](extraction_examples.md).

Each example contains:

- original document text;
- generated JSON;
- reference JSON;
- strict and semantic evaluation results;
- identified mismatches.

The examples are generated automatically from previously saved model responses.

## 11. Error Analysis

The following limitations were observed:

1. Markdown fences surrounding JSON responses.
2. Unwanted normalization of entity strings.
3. Incorrect entity boundaries.
4. Missing repeated mentions.
5. Content filter refusals.
6. Inconsistent representations of missing collections.

The initial legal evaluator incorrectly classified empty lists returned instead of null as hallucinations.

The evaluation methodology was subsequently corrected to distinguish format mismatches from fabricated content.

Offline evaluation enabled metric recalculation without additional API requests.

Detailed error analysis and mitigation strategies are available in [error_analysis.md](error_analysis.md).

## 12. Unit Testing

A total of 39 unit tests were implemented.

| Component | Tests |
|---|---:|
| NER Evaluator | 4 |
| Span Alignment | 5 |
| JSON Parser | 10 |
| Text Preprocessing | 12 |
| Legal Evaluator | 8 |
| Total | 39 |

All tests passed successfully.

```text
39 passed in 0.11s
```

## 13. Research Limitations

- The evaluated NERUS subset is relatively small and may not represent the entire dataset.
- NERUS annotations are associated with the Natasha/Slovnet ecosystem, potentially favoring the conventional baseline.
- The legal dataset contains only seven synthetic documents.
- Large-scale independent human annotation verification was not performed.
- Input length is constrained by characters rather than an exact token budget.
- Span alignment cannot resolve every ambiguous repeated mention.
- A single primary test run was performed for each experimental configuration.
- Conditional F1 may be calculated over different successfully processed subsets.

## 14. Production Readiness

### Advantages of LLM-based extraction

- Flexible entity definitions without dedicated training for every new schema.
- Adaptation to new domains through prompt engineering.
- Extraction of complex domain-specific information.
- Support for nested JSON structures.
- Ability to process relationships between legal attributes.

### Limitations of LLM-based extraction

- Potential hallucinations.
- Inconsistent output formatting.
- Missing entities.
- Higher inference latency.
- Dependency on external APIs for cloud-based models.
- Content filtering restrictions.
- Additional validation and monitoring requirements.

### Advantages of conventional NER

- High inference speed.
- Accurate character-level entity boundaries.
- Specialized entity classification.
- Local deployment capabilities.
- No generative JSON formatting errors.

However, conventional NER models are constrained by their supported entity classes. Arbitrary domain-specific extraction may require additional annotations, rules, models, or post-processing.

### Recommended Production Architecture

A hybrid extraction system may combine:

- conventional NER for standard PER, ORG, and LOC entities;
- LLM-based extraction for complex domain-specific attributes;
- independent output validation;
- failure handling and quality monitoring;
- human review for high-risk legal workflows.

## 15. Conclusion

This project implements a named entity recognition and structured information extraction pipeline using the YandexGPT API.

The system includes dataset preparation, prompt engineering, structured output, JSON parsing, schema validation, span alignment, and quantitative evaluation.

The conventional Natasha model achieved the highest F1 score and lowest measured latency on the evaluated NERUS test subset.

Among the evaluated YandexGPT configurations, few-shot prompting achieved the highest test-set F1.

On seven synthetic legal documents, YandexGPT correctly extracted all annotated target fields after normalization of equivalent missing collection representations.

YandexGPT can therefore be considered a candidate component for production information extraction systems, provided that appropriate validation, failure handling, monitoring, and independent quality evaluation mechanisms are implemented.

Under the conditions of this experiment, conventional NER demonstrated greater efficiency for large-scale extraction of standard entity classes.

LLM-based extraction remains particularly valuable for flexible, domain-specific information extraction tasks.

## 16. Security

API credentials must be stored in a local `.env` file excluded from version control.

The repository provides an `.env.example` configuration template without active credentials.

The legal dataset contains synthetic documents rather than real client contracts.

Repository files and Git history must be checked for exposed secrets before publication.