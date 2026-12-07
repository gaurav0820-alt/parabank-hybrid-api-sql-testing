"""Collects the test inventory of a pytest project without running any test."""
import pytest


class _Collector:
    def __init__(self):
        self.items = []

    def pytest_collection_modifyitems(self, items):
        for item in items:
            feature = next((m.args[0] for m in item.iter_markers("allure_label")
                            if m.kwargs.get("label_type") == "feature"), "Other")
            markers = sorted({m.name for m in item.iter_markers()} &
                             {"smoke", "regression", "e2e", "api", "ui", "db"})
            self.items.append({"nodeid": item.nodeid, "feature": feature, "markers": markers})


def collect() -> list[dict]:
    collector = _Collector()
    pytest.main(["--collect-only", "-q", "-p", "no:cacheprovider", "-o", "addopts="], plugins=[collector])
    return collector.items
