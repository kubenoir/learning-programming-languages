"""A követett futások lekérdezése és összevetése az MLflow Python API-jával."""
import os
from pathlib import Path

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")

import mlflow  # noqa: E402

mlflow.set_tracking_uri(f"sqlite:///{Path(__file__).resolve().parent / 'mlflow.db'}")
futasok = mlflow.search_runs(experiment_names=["babfelismero"], order_by=["metrics.legjobb_valid_pontossag DESC"])
oszlopok = {"tags.mlflow.runName": "futás", "params.lr": "lr", "params.korszakok": "korszak",
            "params.adat_verzio": "adat", "params.kod_verzio": "kód",
            "metrics.legjobb_valid_pontossag": "valid", "metrics.teszt_pontossag": "teszt",
            "metrics.tanitasi_ido_mp": "idő (s)"}
tabla = futasok[list(oszlopok)].rename(columns=oszlopok)
print(tabla.round(3).to_string(index=False))

legjobb = futasok.iloc[0]
print(f"\nA validáció alapján választott futás: {legjobb['tags.mlflow.runName']} (azonosító {legjobb.run_id[:8]}…)")
# Az artifact_uri abszolút út; a lépés mappájához viszonyítva írjuk ki
mappa = Path(__file__).resolve().parent
print(f"A modellfájlja: {Path(legjobb.artifact_uri.removeprefix('file://')).relative_to(mappa) / 'modell.pt'}")
