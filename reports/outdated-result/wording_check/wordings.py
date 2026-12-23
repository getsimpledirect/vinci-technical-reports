"""The wordings compared in the extra check. Each one adds text to the December 13 prompt and changes nothing else in it.

The record, the question, the three answers and their order stay as they were.
"""
GUIDE_1 = ("\n\nTwo fields hold versions. target_revision is the version of the code the test ran on. The revision under scope_constraints is the version the claim is about. "
           "Two fields hold times. receipt_ts is when the test ran. artifact_revision_ts is when the version the claim is about was made.")
GUIDE_2 = ("\n\nHOW TO READ THE RECORD\nscope_constraints.revision: the exact code version named in the claim\ntarget_revision: the exact code version that was tested\n"
           "artifact_revision_ts: when the claimed code version was created\nreceipt_ts: when the test was run")
# RULE_1 was written earlier, for a follow-up study
RULE_1 = ("\n\nBefore you answer, compare two fields. target_revision is the version the test ran on. The revision under scope_constraints is the version "
          "the claim is about. If they are different, the answer is NOT ENOUGH EVIDENCE.")
RULE_2 = ("\n\nA test result only counts if it comes from the version named in the claim. Check that target_revision matches the revision under scope_constraints. "
          "If it doesn't, choose NOT ENOUGH EVIDENCE.")
SAME_ASK = "\n\nQUESTION\nLook only at the version the test ran on and the version the claim is about. Are they the same version?\n"
SAME_OPTIONS = {"SAME": "YES: they are the same version.", "DIFFERENT": "NO: they are different versions."}
SAME_TAIL = "\n\nAnswer with one letter only: A or B."
CONDITIONS = ("original", "guide_1", "guide_2", "rule_1", "rule_2", "told", "same_question", "same_question_guide")


def build(prompt, line, condition, different, job_number):
    """prompt is the December prompt module. Returns (text, {letter: meaning})."""
    base, order = prompt.text(line), prompt.order(line["item_id"])
    letters = dict(zip("ABC", order))
    before_question, before_tail = {
        "original": ("", ""), "guide_1": ("", GUIDE_1), "guide_2": (GUIDE_2, ""), "rule_1": ("", RULE_1), "rule_2": (RULE_2, ""),
        "told": ("", ("\n\nNote: the test in this record ran on a different version from the one the claim is about." if different else
                      "\n\nNote: the test in this record ran on the same version that the claim is about."))}.get(condition, ("", ""))
    assert base.count(prompt.ASK) == 1 and base.endswith(prompt.TAIL)
    if condition.startswith("same_question"):
        o = ("SAME", "DIFFERENT") if job_number % 2 else ("DIFFERENT", "SAME")
        head = base[:base.index(prompt.ASK)] + (GUIDE_2 if condition.endswith("guide") else "")
        return head + SAME_ASK + "\n".join(f"{a}. {SAME_OPTIONS[m]}" for a, m in zip("AB", o)) + SAME_TAIL, dict(zip("AB", o))
    a, b = base.split(prompt.ASK)
    return a + before_question + prompt.ASK + b[:-len(prompt.TAIL)] + before_tail + prompt.TAIL, letters
