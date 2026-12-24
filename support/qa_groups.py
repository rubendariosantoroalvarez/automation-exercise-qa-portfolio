"""Exact audited read-only Selenium groups; no arbitrary node selection."""

# Current read-only lane is complete; historical commands are documented.
QA_GROUPS = {}

ROOT_SETUP_GROUPS = frozenset()


def prepare_group_root(group, admission_number, visit):
    """One normal root preparation only where the first test goes directly to a subpage."""
    if group not in QA_GROUPS:
        raise ValueError("Unknown read-only group")
    if group in ROOT_SETUP_GROUPS and admission_number == 1:
        visit("/")
        return True
    return False
