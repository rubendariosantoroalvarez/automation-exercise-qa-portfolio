"""Local inert record retirement checks with synthetic test doubles; no API/browser."""
import json
from types import SimpleNamespace
import pytest
from scripts.recover_inert_ui062 import validate_record,retire_local_record,InertHold

pytestmark=pytest.mark.offline

def record(**change):
    return json.dumps(dict(target="https://automationexercise.com",email="qa-portfolio-"+"a"*32+"@example.invalid",password="Qa-"+"b"*28,state="pending_or_uncertain",**change)).encode()

def test_expected_generic_pending_schema_only():
    validate_record(record())

@pytest.mark.parametrize("key,value",[("email","other@example.invalid"),("password","bad"),("target","https://example.invalid"),("state","prepared"),("extra","unsupported")])
def test_unrecognized_record_holds(key,value):
    raw=json.loads(record());raw[key]=value
    with pytest.raises(InertHold):validate_record(json.dumps(raw).encode())

def test_native_store_retires_same_identity_and_zero_only(tmp_path):
    p=tmp_path/"a.json";p.write_bytes(record());identity=object();calls=[]
    class Store:
        def read_record(self,root,name):calls.append("native-read");return p.read_bytes(),identity
        def retire_record(self,root,name,actual):
            assert actual is identity and root==tmp_path and name==p.name
            calls.append("native-retire");p.unlink()
    retire_local_record(Store(),tmp_path,p.name)
    assert calls==["native-read","native-retire"] and not any(tmp_path.iterdir())

def test_unverified_record_never_retires(tmp_path):
    p=tmp_path/"a.json";p.write_text("{}")
    store=SimpleNamespace(read_record=lambda *_:(p.read_bytes(),object()),retire_record=lambda *_:pytest.fail("unexpected"))
    with pytest.raises(InertHold):retire_local_record(store,tmp_path,p.name)
    assert p.exists()

def test_unrecognized_evidence_zip_holds(tmp_path):
    from scripts.recover_inert_ui062 import verify_proof
    candidate=tmp_path/"proof.zip";candidate.write_bytes(b"not actual reviewed proof")
    with pytest.raises(InertHold):verify_proof(candidate)


def test_stage_markers_success_are_fixed_and_no_record_values(tmp_path,capsys):
    p=tmp_path/"a.json"; p.write_bytes(record()); identity=object()
    class Store:
        def read_record(self,root,name): return p.read_bytes(),identity
        def retire_record(self,root,name,actual):
            assert actual is identity
            p.unlink()
    retire_local_record(Store(),tmp_path,p.name)
    out=capsys.readouterr().out
    markers=[line for line in out.splitlines() if line.startswith("INERT_UI062_STAGE: ")]
    assert markers==["INERT_UI062_STAGE: "+stage+":"+state for stage in ("native-read","schema","native-retire","verify-zero") for state in ("before","after")]
    assert "qa-portfolio-" not in out and "Qa-" not in out and str(tmp_path) not in out and p.name not in out

def test_schema_failure_reports_stage_and_type_only(tmp_path,capsys):
    from scripts.recover_inert_ui062 import report_failure
    p=tmp_path/"a.json"; p.write_text("{}")
    store=SimpleNamespace(read_record=lambda *_:(p.read_bytes(),object()),retire_record=lambda *_:pytest.fail("unexpected"))
    with pytest.raises(InertHold) as exc:
        retire_local_record(store,tmp_path,p.name)
    report_failure(exc.value)
    out=capsys.readouterr().out
    assert "INERT_UI062_STAGE_FAILURE: schema:before type=InertHold" in out
    assert "native-retire" not in out and str(exc.value) not in out and str(tmp_path) not in out and p.exists()

def test_native_exception_message_never_emitted(capsys):
    from scripts.recover_inert_ui062 import stage,report_failure
    stage("native-read","before")
    report_failure(RuntimeError("PRIVATE_MESSAGE_MUST_NOT_LEAK"))
    out=capsys.readouterr().out
    assert "INERT_UI062_STAGE_FAILURE: native-read:before type=RuntimeError" in out
    assert "PRIVATE_MESSAGE_MUST_NOT_LEAK" not in out

def test_historical_source_pins_are_exact_and_current_revision_fails_closed(monkeypatch,tmp_path):
    import ast,hashlib,re
    from pathlib import Path
    root=Path(__file__).resolve().parents[2]
    tree=ast.parse((root/"scripts/recover_inert_ui062.py").read_text(encoding="utf-8"))
    assignment=next(node for node in tree.body if isinstance(node,ast.Assign)
                    and any(isinstance(target,ast.Name) and target.id=="SOURCE_SHA" for target in node.targets))
    pins=ast.literal_eval(assignment.value)
    # Exact previously verified V40 owned_ui and V37 conftest/recovery manifest hashes.
    expected={"support/owned_ui.py":"6ff260872c17b1a03c385a8330fcf42d61d9fdc442656e92fad00e466ab9e184",
              "tests/ui/conftest.py":"75075b37995e37b7d33baa607bc59d0612e7521a9bd2d87ac0f9969467a1ee80",
              "support/recovery.py":"41607d58038fc7a848655d83c146d6000cc4a9751fb6d654c9372138fa3a0f5d"}
    assert pins==expected
    assert all(re.fullmatch(r"[a-f0-9]{64}",sha) for sha in pins.values())
    # The verified V44 exact source/test remains in the private historical
    # V40-based branch, where it passed against all three immutable bytes.
    # This current integrated revision is not V40 and must NOT permit retirement.
    import scripts.recover_inert_ui062 as recovery
    assert hashlib.sha256((root/"support/recovery.py").read_bytes()).hexdigest()==pins["support/recovery.py"]
    assert any(hashlib.sha256((root/name).read_bytes()).hexdigest()!=sha for name,sha in pins.items())
    monkeypatch.setattr(recovery,"verify_proof",lambda *_:pytest.fail("wrong revision reached evidence"))
    monkeypatch.chdir(root)
    with pytest.raises(InertHold):
        recovery.exact_scope(root,"a"*32+".json",tmp_path/"nonexistent.zip",recovery.ATTESTATION)

