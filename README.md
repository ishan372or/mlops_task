# MLOps Batch Processing Task

## Local Run Instructions

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the pipeline:

```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

---

## Docker Build Instructions

Build Docker image:

```bash
docker build -t project .
```

---

## Docker Run Instructions

Run container:

```bash
docker run --rm -v "%cd%:/app" project
```

---

## Example metrics.json

```json
{
  "version": "v1",
  "rows_processed": 9996,
  "metric": "signal_rate",
  "value": 0.4991,
  "latency_ms": 32,
  "seed": 42,
  "status": "success"
}
```

---

## Notes

- Rolling mean is computed using the configurable window from `config.yaml`
- First `window - 1` rows produce NaN rolling means and are excluded from signal computation
- Logs are written to `run.log`
- Metrics are written to `metrics.json`