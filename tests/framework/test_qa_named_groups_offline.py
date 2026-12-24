"""Local allowlist and root-preparation policy checks; no browser/network."""
import re
import pytest
from pages.consent import QAConsentApproval, ConsentBlocked
from support.qa_groups import QA_GROUPS, prepare_group_root

pytestmark=pytest.mark.offline


def test_exact_audited_groups_are_disjoint_bounded_and_exclude_prior_passes_or_mutations():
    # Entire read-only worklist attempted; no previous case admitted by a pending group.
    assert QA_GROUPS=={}


def test_root_preparation_once_only_for_direct_subpage_groups():
    # Former direct-root groups are retained in historical evidence, not runnable pending work.
    calls=[]
    for group in ("search_pending","category_034_retest","categories_pending","brands","detail_pending_020_021","surface_catalog"):
        with pytest.raises(ValueError):prepare_group_root(group,1,calls.append)
    assert not calls


def test_unknown_group_refused_before_root():
    calls=[]
    with pytest.raises(ValueError):prepare_group_root("arbitrary",1,calls.append)
    assert not calls


@pytest.mark.parametrize("limit",[0,9,True,2.0])
def test_bad_limit_refused(tmp_path,limit):
    with pytest.raises(ValueError):QAConsentApproval(tmp_path,batch=True,limit=limit)


def test_eight_admissions_exact_boundary(tmp_path):
    p=tmp_path/"ae-qa-consent-test";p.mkdir()
    class Driver:
        current_url="about:blank"
        capabilities={"chrome":{"userDataDir":str(p)}}
    d=Driver();a=QAConsentApproval(p,batch=True,limit=8)
    a.admit_navigation(d)
    d.current_url="https://automationexercise.com/products"
    for _ in range(7):a.admit_navigation(d)
    assert a.admissions==8
    with pytest.raises(ConsentBlocked):a.admit_navigation(d)
