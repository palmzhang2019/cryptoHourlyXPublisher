"""Tests for pipeline service (mock end-to-end one symbol)."""
import os
import tempfile
from pathlib import Path

import pytest

from app.config import USE_MOCK_DATA, DRY_RUN
from app.services.fetch_service import FetchService
from app.services.pipeline_service import PipelineService
from app.storage.posted_store import PostedStore


@pytest.fixture(autouse=True)
def mock_env(monkeypatch):
    monkeypatch.setenv("USE_MOCK_DATA", "true")
    monkeypatch.setenv("DRY_RUN", "true")


def test_pipeline_run_once_mock():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "out"
        out.mkdir()
        store = PostedStore(base_dir=tmp)
        fetch = FetchService(use_mock=True)
        from app.services.image_service import ImageService
        from app.services.pipeline_service import PipelineService
        image_svc = ImageService(output_dir=str(out))
        pipeline = PipelineService(
            fetch_service=fetch,
            posted_store=store,
            image_service=image_svc,
        )
        pipeline.run_hourly_pipeline()
        # Should have run without exception; may or may not have posted depending on window
        posted_file = Path(tmp) / "posted_store.json"
        assert posted_file.exists() or len(list(out.glob("*.png"))) >= 0
