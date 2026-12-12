"""Subprocess bridge allowing Python 3.7 runtimes to execute the Python 3.12 model pipeline."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional
import joblib
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "delivery_time_model.pkl"


class _BridgedPreprocessor:
    """Minimal proxy exposing get_feature_names_out() from the persisted ColumnTransformer."""

    def __init__(self, feature_names: List[str]) -> None:
        self._feature_names = np.array(feature_names)

    def get_feature_names_out(self) -> np.ndarray:
        return self._feature_names


class _BridgedEstimator:
    """Minimal proxy exposing get_params() and feature_importances_ from the saved estimator."""

    def __init__(self, class_name: str, params: Dict[str, Any], importances: List[float]) -> None:
        self._class_name = class_name
        self._params = params
        self.feature_importances_ = np.array(importances, dtype=float)

    def get_params(self, deep: bool = True) -> Dict[str, Any]:
        return dict(self._params)


class BridgedModelProxy:
    """Drop-in proxy for the persisted Scikit-learn Pipeline via a Python 3.12 worker."""

    def __init__(self, python_exe: str = "py", python_flag: str = "-3.12") -> None:
        self.python_cmd = [python_exe, python_flag] if python_flag else [python_exe]
        meta = self._invoke("inspect")
        self.named_steps = {
            "preprocessor": _BridgedPreprocessor(meta["feature_names"]),
            "model": _BridgedEstimator(
                meta["estimator_class"],
                meta["params"],
                meta["feature_importances"],
            ),
        }
        self.estimator_class = meta["estimator_class"]

    def _invoke(self, action: str, payload: Optional[dict] = None) -> dict:
        cmd = self.python_cmd + ["-m", "src.model_bridge", action]
        proc = subprocess.run(
            cmd,
            input=json.dumps(payload) if payload is not None else "",
            capture_output=True,
            text=True,
            cwd=str(BASE_DIR),
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.strip() or f"Bridge worker exited with code {proc.returncode}")
        return json.loads(proc.stdout)

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        records = df.where(pd.notna(df), None).to_dict(orient="records")
        res = self._invoke("predict", {"columns": list(df.columns), "rows": records})
        return np.array(res["predictions"], dtype=float)


def probe_python312_bridge() -> Optional[BridgedModelProxy]:
    """Return a BridgedModelProxy if Python 3.12 with scikit-learn is available on this host."""
    try:
        return BridgedModelProxy("py", "-3.12")
    except Exception:
        return None


def _cli_main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python -m src.model_bridge <inspect|predict>")

    action = sys.argv[1]
    model = joblib.load(MODEL_PATH)

    if action == "inspect":
        pre = model.named_steps["preprocessor"]
        est = model.named_steps["model"]
        params = {k: (v if isinstance(v, (int, float, str, bool, type(None))) else str(v)) for k, v in est.get_params().items()}
        payload = {
            "steps": list(model.named_steps.keys()),
            "estimator_class": type(est).__name__,
            "params": params,
            "feature_names": [str(f) for f in pre.get_feature_names_out()],
            "feature_importances": [float(x) for x in getattr(est, "feature_importances_", [])],
        }
        print(json.dumps(payload))
    elif action == "predict":
        raw_in = sys.stdin.read()
        data = json.loads(raw_in)
        df = pd.DataFrame(data["rows"], columns=data["columns"])
        preds = model.predict(df)
        print(json.dumps({"predictions": [float(p) for p in preds]}))
    else:
        raise SystemExit(f"Unknown action: {action}")


if __name__ == "__main__":
    _cli_main()
