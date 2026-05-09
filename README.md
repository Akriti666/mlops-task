# MLOps Batch Processing Task

## Overview

This project implements a minimal MLOps-style batch processing pipeline.

Features:
- YAML configuration
- Deterministic runs via seed
- Rolling mean signal generation
- Structured metrics output
- Logging
- Dockerized execution

---

## Local Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run:

```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

---

## Docker Run

Build image:

```bash
docker build -t mlops-task .
```

Run container:

```bash
docker run --rm mlops-task
```

---

## Example metrics.json

```json
{
  "version": "v1",
  "rows_processed": 10000,
  "metric": "signal_rate",
  "value": 0.499,
  "latency_ms": 127,
  "seed": 42,
  "status": "success"
}
```