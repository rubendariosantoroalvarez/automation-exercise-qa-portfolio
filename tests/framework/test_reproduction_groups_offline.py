"""Static exact regression inventory; no site calls."""
import csv,re
from pathlib import Path
import pytest
from support.reproduction_groups import REPRO_GROUPS,prepare_reproduction_root

pytestmark=pytest.mark.offline

def test_regression_groups_exact_readonly_trace_ids():
    with (Path(__file__).resolve().parents[2]/"docs/ui-traceability.csv").open(newline="") as stream:
        rows=list(csv.DictReader(stream))
    expected={row["pytest_nodeid"] for row in rows
              if int(row["id"].split("-")[1]) in set(range(1,10))|set(range(16,47))}
    actual=[node for nodes in REPRO_GROUPS.values() for node in nodes]
    assert len(actual)==len(set(actual))==40
    assert set(actual)==expected and all(len(nodes)==8 for nodes in REPRO_GROUPS.values())

@pytest.mark.parametrize("group",tuple(REPRO_GROUPS))
def test_regression_root_once_and_only_when_needed(group):
    calls=[]
    first=prepare_reproduction_root(group,1,calls.append)
    assert first==(group!="regression_navigation")
    assert not prepare_reproduction_root(group,2,calls.append)
    assert calls==(["/"] if first else [])

def test_unknown_regression_group_rejected():
    with pytest.raises(ValueError):prepare_reproduction_root("stateful",1,lambda _:pytest.fail("unexpected"))
