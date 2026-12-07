# Policy experiments

Superseded by the replicated study: see **[results/RESULTS.md](../results/RESULTS.md)** for the
design, the tables with confidence intervals, the figures and their interpretation.

Run it with `uv run python -m evaluate.run_experiments` (in-process backend, ~1 h on 3 workers) or
`--backend kafka` (the same replays through Docker Kafka + Java; main study only, slow). The
in-process simulator and the Kafka stack produce identical results (`tests/test_kafka_integration.py`).
