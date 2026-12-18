# LLM NER Benchmark

### Russian Named Entity Recognition & Legal Information Extraction

![Python](https://img.shields.io/badge/Python-3.11-blue)
![YandexGPT](https://img.shields.io/badge/YandexGPT-5.1-red)
![Qwen3](https://img.shields.io/badge/Qwen3-8B-purple)
![Ollama](https://img.shields.io/badge/Ollama-Local_Inference-black)
![Natasha](https://img.shields.io/badge/Natasha-NER-green)
![Pydantic](https://img.shields.io/badge/Pydantic-Validation-E92063)
![Tests](https://img.shields.io/badge/Unit_Tests-39_passed-brightgreen)

## Overview

An experimental framework for benchmarking large language models against conventional Named Entity Recognition models on Russian-language documents.

The project combines standardized NER evaluation with domain-specific legal information extraction, investigating the effects of prompt engineering, structured output generation, response validation, model refusals, and inference latency.

The framework provides reproducible experiments using cloud-based and locally deployed models.

## Key Features

- Cloud-based inference with YandexGPT 5.1.
- Local LLM inference with Qwen3-8B through Ollama.
- Conventional NER baseline using Natasha.
- Zero-shot and few-shot prompting.
- JSON Schema structured output.
- Pydantic response validation.
- Character-level entity span alignment.
- Precision, Recall, Micro-F1, and Macro-F1.
- Document coverage and content filter analysis.
- Legal information extraction.
- Strict and semantic evaluation.
- Offline metric recalculation.
- Automatic report and visualization generation.
- 39 unit tests.

## Architecture

```mermaid
flowchart TD
    A[Input Documents] --> B[Data Preparation]

    A1[NERUS Dataset] --> A
    A2[Synthetic Legal Documents] --> A

    B --> C[Prompt Builder]
    B --> D[Natasha NER]

    C --> E[YandexGPT API]
    C --> F[Ollama / Qwen3-8B]

    E --> G[JSON Parser]
    F --> G

    G --> H[Schema Validation]

    H --> I[NER Span Alignment]
    H --> J[Legal Field Extraction]

    D --> K[NER Evaluation Engine]
    I --> K
    J --> L[Legal Evaluation Engine]

    K --> M[Metrics and Reports]
    L --> M

    M --> N[JSON / CSV / Visualizations]
    M --> O[Error Analysis]
```

## Datasets

### NERUS

Russian-language news documents annotated with three named entity classes:

- PER — persons;
- ORG — organizations;
- LOC — locations.

| Parameter | Development | Test |
|---|---:|---:|
| Documents | 20 | 100 |
| Named entities | 220 | 1,356 |
| PER | 58 | 434 |
| ORG | 70 | 428 |
| LOC | 92 | 494 |

The benchmark uses exact character-span and entity-label matching.

Source: [NERUS Dataset](https://github.com/natasha/nerus).

### Legal Information Extraction

A synthetic dataset of seven legal documents covering:

- supply agreements;
- lease agreements;
- service agreements;
- non-disclosure agreements;
- missing information;
- simulated OCR noise;
- multiple currencies.

The system extracts contracting parties, company identifiers, signing dates, expiration dates, monetary amounts, currencies, and contractual deadlines.

Dataset: [Legal Documents](data/legal/documents.json).

## Benchmark Results

### NERUS Test Set

| Model | Strategy | Precision | Recall | Micro-F1 |
|---|---|---:|---:|---:|
| **Natasha** | Classic NER | **0.9522** | **0.9550** | **0.9536** |
| YandexGPT 5.1 | Few-shot | 0.8207 | 0.4086 | 0.5455 |
| YandexGPT 5.1 | Structured | 0.7341 | 0.3665 | 0.4889 |
| YandexGPT 5.1 | Zero-shot | 0.7055 | 0.3569 | 0.4740 |
| Qwen3-8B | Structured | 0.4873 | 0.4233 | 0.4530 |

![Precision, Recall and F1](reports/figures/precision_recall_f1.png)

### Coverage and Conditional Performance

| Model | Strategy | Coverage | Filter Rate | Conditional F1 |
|---|---|---:|---:|---:|
| Natasha | Classic NER | 100% | 0% | 0.9536 |
| YandexGPT | Few-shot | 66% | 34% | 0.7636 |
| YandexGPT | Structured | 66% | 34% | 0.6841 |
| YandexGPT | Zero-shot | 67% | 33% | 0.6549 |
| Qwen3-8B | Structured | 100% | 0% | 0.4530 |

![Model comparison](reports/figures/model_comparison.png)

![Coverage comparison](reports/figures/coverage_comparison.png)

Conditional F1 measures extraction quality on successfully processed documents, whereas end-to-end F1 accounts for processing failures.

### Development vs Test

![Development vs Test](reports/figures/dev_vs_test.png)

### Inference Latency

| Model | Strategy | Mean latency |
|---|---|---:|
| Natasha | Classic NER | 14.2 ms |
| YandexGPT | Zero-shot | 669.8 ms |
| YandexGPT | Few-shot | 696.0 ms |
| YandexGPT | Structured | 717.9 ms |
| Qwen3-8B | Structured | 7,089.4 ms |

![Latency comparison](reports/figures/latency_comparison.png)

Local inference was evaluated on an NVIDIA GeForce RTX 4070 Laptop GPU with 8 GB of VRAM. Cloud API latency includes network overhead.

The complete experimental results are available in [benchmark_summary.csv](reports/benchmark_summary.csv).

## Legal Information Extraction Results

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

![Legal extraction accuracy](reports/figures/legal_accuracy.png)

These results were obtained on seven synthetic legal documents. They should not be generalized to arbitrary real-world legal data without additional evaluation.

### JSON Reliability

| Metric | Result |
|---|---:|
| Raw JSON Validity | 0% |
| Parsed JSON Validity | 100% |
| Schema Validity | 100% |

![JSON parsing reliability](reports/figures/legal_json_validity.png)

All evaluated legal responses required Markdown fence removal before successful JSON parsing and validation.

### Extraction Example

Illustrative NER output:

```json
{
  "entities": [
    {
      "text": "Иван Петров",
      "label": "PER",
      "start": 0,
      "end": 11
    },
    {
      "text": "Сбере",
      "label": "ORG",
      "start": 23,
      "end": 28
    },
    {
      "text": "Москве",
      "label": "LOC",
      "start": 31,
      "end": 37
    }
  ]
}
```

Actual legal extraction results for all seven documents are available in [Extraction Examples](reports/extraction_examples.md).

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.11 |
| Cloud LLM | YandexGPT 5.1 |
| Local LLM | Qwen3-8B |
| Local inference | Ollama |
| Conventional NER | Natasha |
| API integration | Requests |
| Schema validation | Pydantic |
| Data analysis | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn |
| Testing | Pytest |
| Version control | Git, GitHub |

## Project Structure

```text
llm-ner-benchmark/
├── data/
│   ├── raw/
│   ├── processed/
│   └── legal/
│       └── documents.json
├── prompts/
│   ├── ner_system.txt
│   ├── ner_few_shot.txt
│   ├── legal_system.txt
│   └── legal_few_shot.txt
├── src/
│   ├── clients/
│   ├── utils/
│   ├── config.py
│   ├── evaluator.py
│   ├── extractor.py
│   ├── legal_extractor.py
│   ├── parser.py
│   ├── preprocessor.py
│   ├── prompt_builder.py
│   └── schemas.py
├── scripts/
│   ├── prepare_dataset.py
│   ├── benchmark_ner.py
│   ├── benchmark_natasha.py
│   ├── evaluate_legal.py
│   ├── analyze_coverage.py
│   ├── analyze_errors.py
│   ├── build_report.py
│   └── build_examples.py
├── reports/
│   ├── figures/
│   ├── REPORT.md
│   ├── error_analysis.md
│   ├── extraction_examples.md
│   ├── prompt_examples.md
│   └── benchmark_summary.csv
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure API credentials

Copy `.env.example` to `.env` if the file does not already exist.

```powershell
Copy-Item .env.example .env
```

Configure the Yandex Cloud API key, folder ID, model settings, and local Ollama configuration according to the template.

Never commit real API credentials to version control.

### 4. Prepare the dataset

Download the original NERUS corpus:

```powershell
New-Item -ItemType Directory -Path data/raw -Force

curl.exe -L --fail --retry 3 "https://storage.yandexcloud.net/natasha-nerus/data/nerus_lenta.conllu.gz" -o "data/raw/nerus_lenta.conllu.gz"
```

Prepare the development and test subsets:

```powershell
python -m scripts.prepare_dataset
```

The raw corpus and generated datasets are excluded from version control.

### 5. Configure Ollama

Install Ollama and download the local model:

```powershell
ollama pull qwen3:8b
```

Ensure that the Ollama service is running before executing local inference experiments.

## Usage

### Check model connectivity

```powershell
python -m scripts.check_yandex_api
python -m scripts.check_ollama
python -m scripts.check_natasha
```

### Benchmark YandexGPT

```powershell
python -m scripts.benchmark_ner --backend yandex --split test --strategy all
```

### Benchmark Qwen3-8B

```powershell
python -m scripts.benchmark_ner --backend ollama --split test --strategy structured
```

### Benchmark Natasha

```powershell
python -m scripts.benchmark_natasha --split test
```

### Evaluate legal information extraction

Online evaluation:

```powershell
python -m scripts.evaluate_legal
```

Recalculate the original legal experiment using saved responses without additional API requests:

```powershell
python -m scripts.evaluate_legal --offline
```

### Generate reports

```powershell
python -m scripts.analyze_coverage
python -m scripts.build_report
python -m scripts.build_examples
```

### Run unit tests

```powershell
python -m pytest tests -v
```

```text
39 passed in 0.11s
```

## Key Findings

1. Natasha achieved the highest end-to-end F1 and lowest measured inference latency on the evaluated NERUS subset.
2. Few-shot prompting improved YandexGPT extraction quality compared with zero-shot prompting.
3. Structured output did not consistently improve semantic extraction quality.
4. Content filtering reduced effective document coverage for the cloud-based LLM.
5. Local Qwen3-8B avoided observed content filter refusals but achieved lower extraction accuracy.
6. Response parsing and validation substantially improved legal JSON reliability.
7. Evaluation methodology must distinguish formatting mismatches from actual hallucinations.

## Research Limitations

- Relatively small NERUS development and test subsets.
- Potential reference annotation bias toward the Natasha/Slovnet ecosystem.
- Synthetic legal dataset containing seven documents.
- No large-scale independent human annotation verification.
- Approximate character-based truncation rather than exact token budgeting.
- Limitations of sequential span alignment.
- Single primary test run per experimental configuration.

## Production Considerations

Conventional NER models are particularly suitable for fast extraction of predefined entity classes.

LLMs provide greater flexibility for domain-specific information extraction and arbitrary output schemas but require additional validation, monitoring, and failure handling.

A hybrid architecture combining specialized NLP models and LLM-based extraction may offer a practical balance between accuracy, flexibility, and operational efficiency.

## Documentation

- [Technical Report](reports/REPORT.md)
- [Error Analysis](reports/error_analysis.md)
- [Extraction Examples](reports/extraction_examples.md)
- [Prompt Engineering Examples](reports/prompt_examples.md)
- [Complete Benchmark Results](reports/benchmark_summary.csv)

## References

- [NERUS](https://github.com/natasha/nerus)
- [Natasha](https://github.com/natasha/natasha)
- [Ollama](https://github.com/ollama/ollama)
- [Yandex Cloud AI Studio](https://yandex.cloud/en/docs/ai-studio/)
- [Pydantic](https://github.com/pydantic/pydantic)

---

This project was developed as an applied research and engineering exercise in LLM-based information extraction, prompt engineering, and model evaluation.