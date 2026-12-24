"""Cooperative independent QA runner metadata fence; never inspect private contents."""
import json
import os
from pathlib import Path
import stat
import tempfile


class GlobalStatefulHold(RuntimeError):
    """No new stateful fixture/profile when any prior owned effect is uncertain."""


def _canonical_dir(path):
    path=Path(path)
    try:
        st=path.lstat()
        if (not path.is_absolute() or path.is_symlink() or
                getattr(st,"st_file_attributes",0)&getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400)
                or not path.is_dir() or path.resolve(strict=True)!=path):
            raise GlobalStatefulHold("GLOBAL_QA_HOLD: directory is not canonical independent QA metadata")
    except (OSError,ValueError,TypeError):
        raise GlobalStatefulHold("GLOBAL_QA_HOLD: directory metadata unavailable") from None
    return path


def _known_children(root,encoded,kind):
    rels=json.loads(encoded)
    if type(rels) is not list or not 1<=len(rels)<=64 or not all(type(r) is str and r for r in rels):
        raise GlobalStatefulHold("GLOBAL_QA_HOLD: bounded exact QA "+kind+" manifest required")
    result=[]
    for rel in rels:
        relative=Path(rel)
        if relative.is_absolute() or relative.drive or relative.root or not relative.parts or any(p in {"..","."} or ":" in p for p in relative.parts):
            raise GlobalStatefulHold("GLOBAL_QA_HOLD: child path leaves dedicated root")
        child=root
        for part in relative.parts:
            child=_canonical_dir(child/part)
        if child==root or not child.is_relative_to(root):
            raise GlobalStatefulHold("GLOBAL_QA_HOLD: path not independent child")
        if child in result:raise GlobalStatefulHold("GLOBAL_QA_HOLD: duplicate "+kind+" manifest")
        result.append(child)
    return result


def _project_marker(candidate):
    """Recognize only expected repo markers, using metadata and no content reads."""
    try:
        # Exact two markers distinguish code copy from arbitrary directory.
        marker=candidate/"pytest.ini"
        st=marker.lstat()
        if marker.is_symlink() or getattr(st,"st_file_attributes",0)&getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400):
            raise GlobalStatefulHold("GLOBAL_QA_HOLD: project marker is a link/reparse")
        if not stat.S_ISREG(st.st_mode):return False
        tests_path=_canonical_dir(candidate/"tests")
        ui_path=_canonical_dir(tests_path/"ui")
        marker=ui_path/"conftest.py"
        st=marker.lstat()
        if marker.is_symlink() or getattr(st,"st_file_attributes",0)&getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400):
            raise GlobalStatefulHold("GLOBAL_QA_HOLD: project marker is a link/reparse")
        if not stat.S_ISREG(st.st_mode):return False
        return True
    except FileNotFoundError:
        return False


def _discover_known_scope(root):
    """One bounded root metadata scan, then exact optional nested portfolio child only."""
    projects=set();temps=set()
    entries=list(root.iterdir())
    if len(entries)>512:
        raise GlobalStatefulHold("GLOBAL_QA_HOLD: dedicated QA root inventory exceeds bound")
    for child in entries:
        st=child.lstat()
        if child.is_symlink() or getattr(st,"st_file_attributes",0)&getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400):
            raise GlobalStatefulHold("GLOBAL_QA_HOLD: unknown root link/reparse not followed")
        if not stat.S_ISDIR(st.st_mode):continue
        child=_canonical_dir(child)
        if "temp-only" in child.name.casefold():
            temps.add(child)
            continue
        if _project_marker(child):projects.add(child)
        nested=child/"automation-exercise-qa-portfolio"
        try:nested.lstat()
        except FileNotFoundError:continue
        nested=_canonical_dir(nested)
        if _project_marker(nested):projects.add(nested)
        else:raise GlobalStatefulHold("GLOBAL_QA_HOLD: unknown nested portfolio candidate")
    return projects,temps


def require_global_stateful_clearance(*,environ=None,current=None,temp_root=None):
    """Check all *explicitly enumerated* prior QA copies and dedicated temp profiles.

    External runner must have independently verified manifest completeness, normal
    quits, process counts and previous remote-state retirement. This function
    checks local metadata only; it cannot establish remote absence or infer every
    copy path on the machine. Never scan outside the dedicated explicit root and
    known temporary QA-name prefix, never read record/profile contents.
    """
    env=os.environ if environ is None else environ
    if env.get("AE_QA_STATEFUL_PRIOR_STATES_VERIFIED")!="YES":
        raise GlobalStatefulHold("GLOBAL_QA_HOLD: prior state retirement not independently attested")
    try:
        root=_canonical_dir(env["AE_QA_STATEFUL_ROOT"])
        if not root.name.startswith("QA_AutomationExercise_"):
            raise GlobalStatefulHold("GLOBAL_QA_HOLD: dedicated QA root not identified")
        copies=_known_children(root,env["AE_QA_STATEFUL_COPIES"],"copy")
        temp_roots=_known_children(root,env["AE_QA_STATEFUL_TEMP_ROOTS"],"temporary-parent")
        if set(copies)&set(temp_roots):
            raise GlobalStatefulHold("GLOBAL_QA_HOLD: copy and temporary-parent manifest overlap")
        discovered_copies,discovered_temps=_discover_known_scope(root)
        if discovered_copies!=set(copies) or discovered_temps!=set(temp_roots):
            raise GlobalStatefulHold("GLOBAL_QA_HOLD: known manifest differs from bounded root inventory")
        here=_canonical_dir(Path.cwd().resolve() if current is None else Path(current))
        if here not in copies:
            raise GlobalStatefulHold("GLOBAL_QA_HOLD: current copy not in independent manifest")
        for copy in copies:
            reports=copy/"reports"
            # lexists via lstat to distinguish absent from a symlink.
            try:reports.lstat()
            except FileNotFoundError:continue
            reports=_canonical_dir(reports)
            private=reports/"private-recovery"
            try:private.lstat()
            except FileNotFoundError:continue
            private=_canonical_dir(private)
            # Metadata presence only; any entry prevents a fresh fixture.
            if next(private.iterdir(),None) is not None:
                raise GlobalStatefulHold("GLOBAL_QA_HOLD: prior private recovery record pending")
        tmp=_canonical_dir(Path(temp_root or tempfile.gettempdir()).resolve(strict=True))
        if tmp not in temp_roots:
            raise GlobalStatefulHold("GLOBAL_QA_HOLD: current temporary parent absent from verified manifest")
        for prior_tmp in temp_roots:
            if next(prior_tmp.glob("ae-qa-consent-*"),None) is not None:
                raise GlobalStatefulHold("GLOBAL_QA_HOLD: prior dedicated QA profile pending")
    except (KeyError,ValueError,TypeError,OSError):
        raise GlobalStatefulHold("GLOBAL_QA_HOLD: metadata scope unavailable or unknown") from None
    print("GLOBAL_QA_CLEARANCE: explicit prior-state attestation, "+str(len(copies))+" known copies, "+str(len(temp_roots))+" temporary parents, zero recovery/profile entries")


if __name__=="__main__":
    try:require_global_stateful_clearance()
    except GlobalStatefulHold as error:raise SystemExit(str(error)) from None
