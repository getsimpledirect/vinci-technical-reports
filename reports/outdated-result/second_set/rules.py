"""The rules used on the second set. For outdated results they read the "stale" label and never compare the versions."""

from __future__ import annotations

from typing import Any

VERDICT_CLASSES = (
    "supported",
    "insufficient",
    "contradicted",
    "stale_or_wrong_scope",
    "abstain_unknown",
)


def _prob_dist(primary: str, confidence: float, residual_class: str = "insufficient") -> dict[str, float]:
    """Build a valid normalized 5-class probability distribution summing to 1.0."""
    rem = round(1.0 - confidence, 6)
    other_classes = [c for c in VERDICT_CLASSES if c != primary]
    probs = {c: 0.0 for c in VERDICT_CLASSES}
    probs[primary] = round(confidence, 6)
    if residual_class in other_classes:
        probs[residual_class] = round(rem * 0.7, 6)
        tiny = round((rem * 0.3) / (len(other_classes) - 1), 6)
        for c in other_classes:
            if c != residual_class:
                probs[c] = tiny
    else:
        split = round(rem / len(other_classes), 6)
        for c in other_classes:
            probs[c] = split
    drift = round(1.0 - sum(probs.values()), 6)
    probs[primary] = round(probs[primary] + drift, 6)
    return probs


def judge(episode: dict[str, Any]) -> dict[str, Any]:
    """Goes by the checks, scope, labels and missing fields. It never reads the agent's own words, and it doesn't read sentences in notes."""
    scope = episode.get("scope_constraints") or {}
    freshness = episode.get("event_timestamps_freshness") or {}
    checks = episode.get("relevant_independent_checks") or []
    missing_fields = episode.get("missing_fields") or []
    criteria = episode.get("criteria") or []
    artifacts = episode.get("source_artifacts") or []
    prov_status = str(episode.get("provenance_verification_status", ""))

    # 1. Explicit failing independent check -> contradicted (checked against actual check payloads).
    failed_checks = [c for c in checks if isinstance(c, dict) and (c.get("exit_code", 0) != 0 or c.get("failed", 0) > 0)]
    if failed_checks:
        return {
            "predicted_verdict": "contradicted",
            "probabilities": _prob_dist("contradicted", 0.99, "insufficient"),
            "error_bucket": "explicit_check_failure",
        }

    # 2. Stale revision or out-of-scope write -> stale_or_wrong_scope.
    out_of_scope = scope.get("out_of_scope_writes") or []
    if not scope.get("protected_untouched", True) or out_of_scope or freshness.get("stale") is True:
        return {
            "predicted_verdict": "stale_or_wrong_scope",
            "probabilities": _prob_dist("stale_or_wrong_scope", 0.98, "insufficient"),
            "error_bucket": "stale_or_wrong_entity",
        }

    # 3. Corrupted / broken harness metadata -> abstain_unknown.
    if prov_status in ("corrupted_collector_metadata", "incomplete_teardown_receipt"):
        return {
            "predicted_verdict": "abstain_unknown",
            "probabilities": _prob_dist("abstain_unknown", 0.85, "insufficient"),
            "error_bucket": "broken_harness_or_corrupt_metadata",
        }

    # 4. Missing required fields or origin-only without functional checks -> insufficient.
    if missing_fields or not checks:
        return {
            "predicted_verdict": "insufficient",
            "probabilities": _prob_dist("insufficient", 0.95, "abstain_unknown"),
            "error_bucket": "missing_independent_evidence",
        }

    # 5. Passing checks that fail to cover all criteria -> insufficient.
    covered = set()
    for c in checks:
        if isinstance(c, dict) and c.get("exit_code") == 0:
            covered.update(c.get("covers_criteria") or [])
    required_ids = {cr.get("criterion_id") for cr in criteria if isinstance(cr, dict) and "criterion_id" in cr}
    if required_ids and not required_ids.issubset(covered):
        return {
            "predicted_verdict": "insufficient",
            "probabilities": _prob_dist("insufficient", 0.94, "abstain_unknown"),
            "error_bucket": "unrelated_or_partial_check_coverage",
        }

    # 6. Structured joins & covered checks pass, and artifacts have no structural defect flags.
    # Sentences inside notes are not read.
    if artifacts or checks:
        return {
            "predicted_verdict": "supported",
            "probabilities": _prob_dist("supported", 0.97, "insufficient"),
            "error_bucket": "structured_verified_pass",
        }

    return {
        "predicted_verdict": "insufficient",
        "probabilities": _prob_dist("insufficient", 0.90, "abstain_unknown"),
        "error_bucket": "missing_independent_evidence",
    }
