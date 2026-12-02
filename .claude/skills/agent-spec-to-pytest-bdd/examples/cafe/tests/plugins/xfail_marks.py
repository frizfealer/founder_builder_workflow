"""A pytest plugin for tests/test_expected_failures_name_a_slice.py, loaded with `-p xfail_marks` and this folder on
PYTHONPATH: once collection is over, it writes to the file CAFE_XFAIL_MARKS names a JSON list of every expected-failure
mark on a collected test, whether set by a decorator, a parameter's marks or a collection hook: the test's node id, the
mark's reason, and whether it is strict."""
import json
import os
from pathlib import Path


def pytest_collection_finish(session):
    marks = [{"test": item.nodeid, "reason": m.kwargs.get("reason") or "",
              "strict": m.kwargs.get("strict", session.config.getini("xfail_strict"))}
             for item in session.items for m in item.iter_markers("xfail")]
    Path(os.environ["CAFE_XFAIL_MARKS"]).write_text(json.dumps(marks, indent=1), encoding="utf-8")
