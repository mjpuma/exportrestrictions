# Reproducing the results

## Environment

Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e '.[experiments,notebook,test]'
```

## Tests

```bash
pytest
```

## Experiments and figures

```bash
python -m toy_export_game.experiments.run --all --out results
python -m toy_export_game.experiments.sensitivity --out results/sensitivity
python notebooks/build_notebook.py   # optional: exploration.ipynb
```

Figures are written under `results/<config>/` and copied to `figures/` for the repository and docs site. The GitHub Actions workflow runs the same experiment driver before `mkdocs build`.

## Documentation site

```bash
python docs/sync_docs.py
pip install -r requirements-docs.txt
mkdocs serve
```

Units follow Agrimate: 1000 t; prices are indices equal to 1 in the calm state. Experiments are seeded; results are deterministic given each YAML config.