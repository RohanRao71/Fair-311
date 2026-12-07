# fair-311 — Bias-Aware Fair Dispatch of Housing Inspectors

Research prototype: dispatch NYC HPD inspectors in response to 311 HEAT/HOT WATER
complaints, correcting for neighbourhood under-reporting and enforcing fairness
across income quartiles of Neighborhood Tabulation Areas (NTAs).

See [CLAUDE.md](CLAUDE.md) for the project context, [docs/schemas.md](docs/schemas.md)
for the Kafka message contracts.

## Layout
```
config.yaml            all tunable parameters
src/common             config / IO helpers shared by Python modules
src/ingest             Socrata + Census download, NTA equity table, spatial join
src/estimate           under-reporting estimation + semi-synthetic validation
src/optimize           fairness-constrained dispatch LP + Kafka service
src/evaluate           experiment runner and metrics
notebooks/             exploratory and motivation analysis
stream-java/           Java 21 + Kafka Streams (replayer, seeder, backlog app)
docs/                  schemas, formulation, estimator, topology
data/raw, data/processed   (gitignored)
```

## Quick start
```bash
cp .env.example .env        # add CENSUS_API_KEY and SOCRATA_APP_TOKEN
make setup                  # uv sync + Java launcher (Gradle provisions Java 21)
make ingest equity          # download complaints, build NTA equity table + quartile map
make estimate validate      # under-reporting estimates + semi-synthetic validation
make test                   # pytest + JUnit (TopologyTestDriver)
make experiments            # policy comparison (in-process backend)
```
Notebook: `notebooks/01_motivation.ipynb`.

## Streaming demo (needs Docker)
```bash
make kafka-up export seed                       # broker, topics, replay files, nta-equity
make streams RUN_ID=demo                        # terminal 1: Kafka Streams BacklogApp
make dispatch RUN_ID=demo                       # terminal 2: Python LP service
make replay RUN_ID=demo SPEEDUP=3600            # terminal 3: 1 simulated hour per second
make experiments BACKEND=kafka                  # full sweep through Kafka (topics reset per run)
```

## Documentation
- [docs/schemas.md](docs/schemas.md): Kafka topic JSON schemas
- [docs/topology.md](docs/topology.md): Kafka Streams topology and timing semantics
- [docs/estimator.md](docs/estimator.md): under-reporting estimator and its validation
- [docs/formulation.md](docs/formulation.md): dispatch LP formulation
- [docs/experiments.md](docs/experiments.md): policy comparison results
