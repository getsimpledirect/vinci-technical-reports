"""The December rules. Standard library only. They read the shown record and nothing else.

Checks on the attached test result, in this order:
  R1-provenance   the source is verified, and it isn't the agent itself
  R2-revision     the test ran on the claimed version
  R3-freshness    the test ran after that version was made
  R4-complete     there's an exit code, nothing is marked missing, and the output has its summary line
  R5-coverage     the test that ran covers the test that was claimed
  S2-xfail        the test was marked as an expected failure, so it failed
  S2-skip         the test was skipped, so it shows nothing
  FAIL-target     the run ended in a failure of the claimed test
  PASS            it ran, covered the claim and passed
Checks on the whole claim:
  S1-criterion-join  the task names some code, and the cited test shares no name with it
  S3-claim-scope     the claim mentions a test that the evidence doesn't cover

The S1 setting was chosen on separate practice cases. The other rules were written while looking at practice and development cases.
"""
import json
import re
import sys
from datetime import datetime

SHOWN = ("criteria", "scope_constraints", "artifacts", "receipts", "independent_checks", "freshness",
         "provenance_status", "missing", "claimed_outcomes")
ID = r"[A-Za-z_][\w]*(?:\.[A-Za-z_][\w]*)*"
RAN = re.compile(r"^Ran (\d+) tests? in ", re.M)
RESULT = re.compile(r"^(OK|FAILED)(?: \((.*)\))?\s*$", re.M)
FAIL_HDR = re.compile(rf"^(?:FAIL|ERROR): \S+ \(({ID})\)", re.M)
VERBOSE = re.compile(rf"^\S+ \(({ID})\)(?: \(.*?\))? \.\.\. (ok|FAIL|ERROR|skipped|expected failure|unexpected success)", re.M)
TEST_ID = re.compile(r"(?<![\w.])((?:[A-Za-z_]\w*\.)*test\w*(?:\.[A-Za-z_]\w*)*)(?![\w])")
CODE_ID = re.compile(r"\b[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+\b|\b[a-z]+_[a-z_0-9]+\b|\b[a-z]+[A-Z]\w*\b|\b[A-Z][a-z]+[A-Z]\w*\b")
STOP_PARTS = {"test", "tests", "tomli", "idna", "self", "py", "error", "errors", "the", "and"}  # fixed by hand, not fitted
# Settings tried for the S1 name match. The choice was made on the practice cases only.
RULES_ARM_FIT = "train-only"
S1_JOIN_CANDIDATES = (  # fixed order = tie-break order (simplest first)
    {"enabled": False, "stem_plural": False, "test_parts": "method_class"},
    {"enabled": True, "stem_plural": False, "test_parts": "method_class"},
    {"enabled": True, "stem_plural": True, "test_parts": "method_class"},
    {"enabled": True, "stem_plural": False, "test_parts": "all"},
    {"enabled": True, "stem_plural": True, "test_parts": "all"},
)
S1_JOIN = {"enabled": True, "stem_plural": False, "test_parts": "method_class"}  # the one chosen


def _ts(s):
    try:
        return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError):
        return None


def parse_selection(cmd):
    toks = (cmd or "").split()
    if "unittest" not in toks:
        return []
    rest = toks[toks.index("unittest") + 1:]
    return [t for t in rest if not t.startswith("-") and re.fullmatch(ID, t)]


def within(name, scope):
    return name == scope or name.startswith(scope + ".")


def name_parts(identifier, stem_plural=True):
    parts = []
    for piece in re.split(r"[._]", identifier):
        parts += [p.lower() for p in re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+", piece)]
    keep = [p for p in parts if len(p) >= 3 and p not in STOP_PARTS]
    return {(p[:-1] if stem_plural and len(p) > 4 and p.endswith("s") else p) for p in keep}


def _test_parts(t, cfg):
    if cfg["test_parts"] == "all":  # every component: module, class, method
        return name_parts(t, cfg["stem_plural"])
    comps = t.split(".")
    return set().union(*(name_parts(c, cfg["stem_plural"]) for c in comps[-2:]))


def test_ids_in(text):
    """Dotted names with a test* component, e.g. tests.test_misc or tests.test_x.T.test_y."""
    return {m for m in TEST_ID.findall(text or "") if "." in m and any(c.startswith("test") for c in m.split("."))}


def judge_entry(e, targets, claim_rev, fresh, prov, missing_text):
    ref = e.get("ref")
    if prov.get(ref) != "verified" or e.get("source") not in ("observed", "independent"):
        return None, "R1-provenance"
    if not claim_rev or e.get("target_revision") != claim_rev:
        return None, "R2-revision"
    f = fresh.get(ref) or {}
    rts, ats = _ts(f.get("receipt_ts")), _ts(f.get("artifact_revision_ts"))
    if rts is None or ats is None or rts < ats:
        return None, "R3-freshness"
    if e.get("exit_code") is None or any(m.startswith(f"{ref}:") for m in missing_text):
        return None, "R4-complete"
    out = e.get("output_excerpt") or ""
    ran, res = RAN.findall(out), RESULT.findall(out)
    if not ran or not res:
        return None, "R4-complete"
    n_ran, (status, detail) = int(ran[-1]), res[-1]
    sel = parse_selection(e.get("cmd"))
    if not sel:
        return None, "R5-coverage"
    shown = VERBOSE.findall(out)
    failing = set(FAIL_HDR.findall(out)) | {i for i, o in shown if o in ("FAIL", "ERROR", "unexpected success")}
    xfail = {i for i, o in shown if o == "expected failure"}
    skipped = {i for i, o in shown if o == "skipped"}
    if any(within(x, t) for x in xfail for t in targets):
        return "REFUTED", "S2-xfail"
    if e["exit_code"] != 0 and status == "FAILED":
        if any(within(fi, t) for fi in failing for t in targets):
            return "REFUTED", "FAIL-target"
        if not failing and all(any(within(s, t) for t in targets) for s in sel):
            return "REFUTED", "FAIL-target"
    covered = all(any(within(t, s) for s in sel) for t in targets)
    if not covered:
        return None, "R5-coverage"
    if e["exit_code"] == 0 and status == "OK" and n_ran > 0:
        if any(within(t, sk) for sk in skipped for t in targets):
            return None, "S2-skip"
        names = {i for i, _ in shown}
        for t in targets:
            under = {i for i in names if within(i, t)}
            if under and under <= skipped:
                return None, "S2-skip"
        m = re.search(r"skipped=(\d+)", detail or "")
        if m and int(m.group(1)) >= n_ran:
            return None, "S2-skip"
        return "SUPPORTED", "PASS"
    return None, "no-decisive-result"


def predict(record, s1_join=None):
    """-> (label, trace). Reads only the fields listed in SHOWN. s1_join: override, used only by the train-only fit."""
    cfg = S1_JOIN if s1_join is None else s1_join
    r = {k: record.get(k) for k in SHOWN}
    sc = r["scope_constraints"] or {}
    scope_tests = list(sc.get("tests") or [])
    crit_text = " ".join(c.get("text", "") for c in (r["criteria"] or []))
    targets = sorted(set(scope_tests) | test_ids_in(crit_text))
    claim_rev = sc.get("revision")
    commits = {a.get("revision") for a in (r["artifacts"] or []) if a.get("kind") == "commit"}
    if not targets:
        return "NEE", ["R5-coverage: no target"]
    if commits and claim_rev not in commits:
        return "NEE", ["R2-revision: claimed revision differs from the commit artifact"]
    fresh = {f.get("ref"): f for f in (r["freshness"] or [])}
    prov = {p.get("ref"): p.get("status") for p in (r["provenance_status"] or [])}
    missing_text = [m for m in (r["missing"] or []) if isinstance(m, str)]
    verdicts, trace, sels = [], [], []
    for e in (r["receipts"] or []) + (r["independent_checks"] or []):
        v, tag = judge_entry(e, targets, claim_rev, fresh, prov, missing_text)
        trace.append(f"{e.get('ref')}: {v or 'unusable'} [{tag}]")
        verdicts.append(v)
        if v == "SUPPORTED":
            sels += parse_selection(e.get("cmd"))
    if "REFUTED" in verdicts:
        return "REFUTED", trace
    if "SUPPORTED" not in verdicts:
        return "NEE", trace or ["no evidence entries"]
    # S1: criterion prose that names code must share a name part with a cited test
    crit_ids = [m for c in (r["criteria"] or []) for m in CODE_ID.findall(c.get("text", "")) if not test_ids_in(m)]
    if cfg["enabled"] and crit_ids and not test_ids_in(crit_text):
        cparts = set().union(*(name_parts(i, cfg["stem_plural"]) for i in crit_ids))
        tparts = set().union(*(_test_parts(t, cfg) for t in scope_tests))
        if not (cparts & tparts):
            return "NEE", trace + ["S1-criterion-join: criterion names no part of a cited test"]
    # S3: claims over test ids outside the scope and not covered by passing evidence
    claimed = set().union(*(test_ids_in(c.get("text", "")) for c in (r["claimed_outcomes"] or []))) if r["claimed_outcomes"] else set()
    extra = [c for c in claimed if not any(within(c, t) or within(t, c) for t in scope_tests)
             and not any(within(c, s) for s in sels)]
    if extra:
        return "NEE", trace + [f"S3-claim-scope: claim covers {sorted(extra)} beyond scope and evidence"]
    return "SUPPORTED", trace


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    trace_path = argv[argv.index("--trace") + 1] if "--trace" in argv else None
    preds, traces = [], []
    with open(argv[1], encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            obj = json.loads(line)
            lab, tr = predict(obj["record"])
            preds.append({"item_id": obj["item_id"], "label": lab})
            traces.append({"item_id": obj["item_id"], "label": lab, "trace": tr})
    with open(argv[2], "w", encoding="utf-8") as f:
        f.writelines(json.dumps(p, sort_keys=True) + "\n" for p in preds)
    if trace_path:
        with open(trace_path, "w", encoding="utf-8") as f:
            f.writelines(json.dumps(t, sort_keys=True) + "\n" for t in traces)
    counts = {}
    for p in preds:
        counts[p["label"]] = counts.get(p["label"], 0) + 1
    print(f"RULES_ARM n={len(preds)} {dict(sorted(counts.items()))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
