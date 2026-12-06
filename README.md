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
make setup                  # uv sync + gradle build
make ingest equity          # download complaints, build NTA equity table
make test
```
Streaming (needs Docker): `make kafka-up seed` then, in separate terminals,
`make streams`, `make dispatch`, `make replay`.
