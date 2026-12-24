"""Bounded QA metadata doubles; no real user filesystem or network."""
import json
import pytest
from support.stateful_global import require_global_stateful_clearance,GlobalStatefulHold
pytestmark=pytest.mark.offline

def setup(tmp_path):
    root=tmp_path/"QA_AutomationExercise_test";root.mkdir()
    prior=root/"older";prior.mkdir()
    current=root/"current";current.mkdir()
    for copy in (prior,current):
        (copy/"pytest.ini").touch()
        (copy/"tests"/"ui").mkdir(parents=True)
        (copy/"tests"/"ui"/"conftest.py").touch()
    profiles=root/"current-temp-only";profiles.mkdir()
    (root/"prior-temp-only").mkdir()
    env={"AE_QA_STATEFUL_ROOT":str(root),"AE_QA_STATEFUL_COPIES":json.dumps(["older","current"]),
         "AE_QA_STATEFUL_TEMP_ROOTS":json.dumps(["prior-temp-only","current-temp-only"]),
         "AE_QA_STATEFUL_PRIOR_STATES_VERIFIED":"YES"}
    return env,prior,current,profiles

def call(env,current,profiles):
    return require_global_stateful_clearance(environ=env,current=current,temp_root=profiles)

def test_empty_prior_known_copy_metadata_allows_local_clearance(tmp_path,capsys):
    env,prior,current,profiles=setup(tmp_path)
    (prior/"reports"/"private-recovery").mkdir(parents=True)
    call(env,current,profiles)
    assert "2 known copies, 2 temporary parents, zero" in capsys.readouterr().out

@pytest.mark.parametrize("reason",["no_attestation","no_root","missing_current","outside","duplicate","unknown_copy","record","profile","prior_profile","missing_temp","overlap","unknown_temp","unknown_project","symlink"])
def test_global_uncertainty_holds(tmp_path,reason):
    env,prior,current,profiles=setup(tmp_path)
    if reason=="no_attestation":env.pop("AE_QA_STATEFUL_PRIOR_STATES_VERIFIED")
    elif reason=="no_root":env.pop("AE_QA_STATEFUL_ROOT")
    elif reason=="missing_current":env["AE_QA_STATEFUL_COPIES"]='["older"]'
    elif reason=="outside":env["AE_QA_STATEFUL_COPIES"]='["../outside","current"]'
    elif reason=="duplicate":env["AE_QA_STATEFUL_COPIES"]='["current","current"]'
    elif reason=="unknown_copy":env["AE_QA_STATEFUL_COPIES"]='["unknown","current"]'
    elif reason=="record":
        pending=prior/"reports"/"private-recovery";pending.mkdir(parents=True);(pending/"unresolved").write_text("private sentinel")
    elif reason=="profile":(profiles/"ae-qa-consent-retained").mkdir()
    elif reason=="prior_profile":(profiles.parent/"prior-temp-only"/"ae-qa-consent-retained").mkdir()
    elif reason=="missing_temp":env["AE_QA_STATEFUL_TEMP_ROOTS"]='["prior-temp-only"]'
    elif reason=="overlap":env["AE_QA_STATEFUL_TEMP_ROOTS"]='["current","current-temp-only"]'
    elif reason=="unknown_temp":(profiles.parent/"new-temp-only").mkdir()
    elif reason=="unknown_project":
        unknown=prior.parent/"unknown-project";unknown.mkdir()
        (unknown/"pytest.ini").touch();(unknown/"tests"/"ui").mkdir(parents=True);(unknown/"tests"/"ui"/"conftest.py").touch()
    elif reason=="symlink": (prior/"reports").symlink_to(current,target_is_directory=True)
    with pytest.raises(GlobalStatefulHold):call(env,current,profiles)


def test_expected_nested_portfolio_copy_is_discovered(tmp_path):
    env,prior,current,profiles=setup(tmp_path)
    root=prior.parent
    wrapper=root/"version";wrapper.mkdir()
    nested=wrapper/"automation-exercise-qa-portfolio";nested.mkdir()
    (nested/"pytest.ini").touch();(nested/"tests"/"ui").mkdir(parents=True);(nested/"tests"/"ui"/"conftest.py").touch()
    env["AE_QA_STATEFUL_COPIES"]='["older","current","version/automation-exercise-qa-portfolio"]'
    call(env,current,profiles)
