import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ml import data_collector as registry


def test_version_activation_and_rollback(tmp_path, monkeypatch):
    models = tmp_path / "models"
    data = tmp_path / "data"
    models.mkdir()
    data.mkdir()
    monkeypatch.setattr(registry, "MODELS_DIR", models)
    monkeypatch.setattr(registry, "DATA_DIR", data)
    monkeypatch.setattr(registry, "REGISTRY", models / "registry.json")

    for version in ("one", "two"):
        folder = models / "versions" / version
        folder.mkdir(parents=True)
        for name in ("isolation_forest.pkl", "fraud_scaler.pkl", "fraud_metrics.json"):
            (folder / name).write_text(version)
        registry.register_model("fraud", version, {}, str(folder / "isolation_forest.pkl"))

    assert (models / "isolation_forest.pkl").read_text() == "one"
    assert registry.activate_model("fraud", "two")["success"]
    assert (models / "isolation_forest.pkl").read_text() == "two"
    assert registry.rollback_model("fraud")["success"]
    assert (models / "isolation_forest.pkl").read_text() == "one"
