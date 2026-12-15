"""A keresés futásai az MLflow-ból: a szülőfutás és a beágyazott próbák állapota és eredménye.
Futtatás (a kereses.py után): python osszevet.py"""
import os
from pathlib import Path

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")

import mlflow  # noqa: E402

mlflow.set_tracking_uri(f"sqlite:///{Path(__file__).resolve().parent.parent / '08-kiserletkovetes' / 'mlflow.db'}")
szulo = mlflow.search_runs(experiment_names=["babfelismero"], filter_string="tags.mlflow.runName = 'optuna-kereses'",
                           order_by=["start_time DESC"], max_results=1).iloc[0]
probak = mlflow.search_runs(experiment_names=["babfelismero"],
                            filter_string=f"tags.mlflow.parentRunId = '{szulo.run_id}'", order_by=["start_time ASC"])
print(f"Szülőfutás: {szulo.run_id[:8]}…, állapot {szulo.status}, teszt {szulo['metrics.teszt_pontossag']:.3f}")
print(probak.groupby("status").size().to_string())
probak["params.lr"] = probak["params.lr"].astype(float).map("{:.1e}".format)
oszlopok = {"tags.mlflow.runName": "futás", "status": "állapot", "params.lr": "lr",
            "metrics.valid_pontossag": "utolsó valid", "metrics.legjobb_valid_pontossag": "legjobb valid"}
print(probak[list(oszlopok)].rename(columns=oszlopok).to_string(index=False, float_format="{:.3f}".format))
