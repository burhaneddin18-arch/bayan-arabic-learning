import os
import sys
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


@pytest.fixture(autouse=True)
def own_user_data(tmp_path, monkeypatch):
    """Tests never touch the learner's own progress, settings or recordings."""
    from app import learning, settings_store, template_store

    monkeypatch.setattr(settings_store, "SETTINGS_PATH", tmp_path / "settings.json")
    monkeypatch.setattr(template_store, "PROGRESS_PATH", tmp_path / "progress.json")
    monkeypatch.setattr(learning.LearningStore.__init__, "__defaults__", (tmp_path / "learning.json",))
    monkeypatch.setattr(learning.OwnWords.__init__, "__defaults__", (tmp_path / "own",))


@pytest.fixture(scope="session")
def app():
    from PySide6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])
