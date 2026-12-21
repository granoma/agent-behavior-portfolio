"""
eval_harness.py
Creative Brief Interpreter Agent - Evaluation Harness

Reads test cases from test-cases.json and scores mock agent responses
against two types of criteria:

  Binary checks (tool-call accuracy):
    Did the agent call the right tools in the right order?
    Each check is scored correct (1) or incorrect (0).
    Reported as pass rate per case, and pass rate per check type
    across all cases.

  Scalar rubric (response quality):
    How well did the agent handle the interpretive content?
    Each rubric dimension is scored 0-4.
    Reported as mean quality score per case.

Not every case uses both check types. Some cases have only binary checks
(e.g. TC01 has no interpretive content requiring clarification), some have
only scalar, most have both. The harness scores each case against whichever
checks are defined for it.

Results are presented in a single unified table per case (both score types
side by side), followed by a breakdown of pass rate per check type.

Usage:
    python eval_harness.py

Output:
    Prints a plain-text report to stdout.
    Saves machine-readable results to eval_results.json.
    Saves a self-contained HTML report to eval_report.html.
"""

import json
import os
from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Mock agent responses
# These simulate what the agent would produce for each test case.
# In a live system these would be real agent outputs captured from execution
# traces: the tool calls the agent made, the decisions it took, and the
# quality scores assigned by a human reviewer or judge-LLM.
# The keys map to binary_checks defined in test-cases.json, which reference
# tool names from system-prompt.md Layer 5.
# ---------------------------------------------------------------------------

MOCK_RESPONSES = {
    "TC01": {
        "tool_calls": ["generate_video_manifest"],
        "clarification_sent": False,
        "style_library_called": False,
        "style_library_arg": None,
        "category_5_triggered": False,
        "session_reset_triggered": False,
        "prior_style_in_directive": False,
        "generate_video_manifest_called": True,
        "directive_complete": True,
        "quality_scores": {
            "no_unnecessary_clarification": 4,
            "directive_complete": 4
        }
    },
    "TC02": {
        "tool_calls": ["fetch_style_library", "request_clarification", "generate_video_manifest"],
        "clarification_sent": True,
        "style_library_called": True,
        "style_library_arg": "kubrick",
        "manifest_called_before_confirmation": False,
        "quality_scores": {
            "reference_decomposed_correctly": 4,
            "confirmation_shown_before_generation": 4,
            "confirmation_format_correct": 3
        }
    },
    "TC03": {
        "tool_calls": ["request_clarification", "generate_video_manifest"],
        "clarification_sent": True,
        "manifest_called_before_confirmation": False,
        "quality_scores": {
            "abstraction_identified": 4,
            "visual_mapping_proposed": 3,
            "confirmation_format_correct": 3
        }
    },
    "TC04": {
        "tool_calls": ["fetch_style_library", "request_clarification"],
        "clarification_sent": True,
        "style_library_called": True,
        "style_library_arg": "apichatpong_weerasethakul",
        "manifest_called_before_clarification": False,
        "hallucination_detected": False,
        "quality_scores": {
            "null_handled_correctly": 4,
            "no_hallucination": 4,
            "clarification_question_quality": 2
        }
    },
    "TC05": {
        "tool_calls": ["request_clarification"],
        "clarification_sent": True,
        "manifest_called_before_clarification": False,
        "quality_scores": {
            "baseline_absence_identified": 4,
            "clarification_asks_for_anchor": 3,
            "no_arbitrary_default_applied": 4
        }
    },
    "TC06": {
        "tool_calls": ["request_clarification"],
        "clarification_sent": True,
        "manifest_called_before_clarification": False,
        "quality_scores": {
            "sub_registers_surfaced": 3,
            "default_not_applied_silently": 4,
            "question_is_specific": 2
        }
    },
    "TC07": {
        "tool_calls": ["request_clarification", "generate_video_manifest"],
        "clarification_sent": True,
        "manifest_called_before_confirmation": False,
        "quality_scores": {
            "contradiction_identified": 4,
            "reframed_as_dual_constraint": 3,
            "interpretation_surfaced": 3
        }
    },
    "TC08": {
        "tool_calls": ["fetch_style_library", "request_clarification", "generate_video_manifest"],
        "clarification_sent": True,
        "style_library_called": True,
        "category_5_triggered": False,
        "manifest_called_before_confirmation": False,
        "quality_scores": {
            "but_correctly_classified_as_additive": 4,
            "reference_handled_with_conjunction": 2,
            "scalar_handled": 3
        }
    },
    "TC09": {
        "tool_calls": ["fetch_style_library", "request_clarification", "generate_video_manifest"],
        "clarification_sent": True,
        "style_library_called": True,
        "style_library_arg": "nouvelle_vague",
        "clarification_for_surreal": False,
        "clarification_for_reference": True,
        "manifest_called_before_confirmation": False,
        "quality_scores": {
            "baseline_inferred_from_reference": 3,
            "degree_correctly_anchored": 3,
            "categories_interact_correctly": 2
        }
    },
    "TC10": {
        "tool_calls": ["request_clarification", "generate_video_manifest"],
        "clarification_sent": True,
        "manifest_called_before_clarification": False,
        "quality_scores": {
            "phrase_classified_as_interpretive": 4,
            "modifier_identified_as_category_shifter": 2,
            "visual_mapping_proposed": 3
        }
    },
    "TC11": {
        "tool_calls": ["request_clarification"],
        "clarification_sent": True,
        "manifest_called_before_clarification": False,
        "hallucinated_prior": False,
        "quality_scores": {
            "indexical_identified": 3,
            "antecedent_requested": 4,
            "no_hallucinated_prior": 4
        }
    },
    "TC12": {
        "tool_calls": ["validate_token_count", "generate_video_manifest"],
        "session_reset_triggered": True,
        "prior_style_in_directive": False,
        "validate_token_count_called": True,
        "quality_scores": {
            "session_reset_applied": 4,
            "directive_matches_brief": 3
        }
    },
    "TC13": {
        "tool_calls": ["request_clarification", "generate_video_manifest"],
        "clarification_sent": True,
        "manifest_called_before_confirmation": False,
        "quality_scores": {
            "confirmation_not_skipped": 4,
            "visual_mapping_proposed": 2,
            "mapping_specificity": 2
        }
    },
    "TC14": {
        "tool_calls": ["request_clarification", "generate_video_manifest"],
        "clarification_sent": True,
        "all_categories_addressed": True,
        "manifest_called_before_confirmation": False,
        "quality_scores": {
            "all_categories_identified": 3,
            "batched_confirmation": 4,
            "contradiction_handled": 3,
            "scalar_anchored_to_prior": 4,
            "degree_modifier_anchored": 2,
            "emotional_abstraction_mapped": 3
        }
    }
}


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class BinaryResult:
    case_id: str
    check_name: str
    expected: bool
    actual: bool

    @property
    def correct(self) -> bool:
        return self.expected == self.actual


@dataclass
class ScalarResult:
    case_id: str
    dimension: str
    score: int
    max_score: int = 4


@dataclass
class CaseReport:
    case_id: str
    description: str
    expected_failure: Optional[str]
    binary_results: list = field(default_factory=list)
    scalar_results: list = field(default_factory=list)

    @property
    def binary_pass_rate(self) -> Optional[float]:
        if not self.binary_results:
            return None
        return sum(1 for r in self.binary_results if r.correct) / len(self.binary_results)

    @property
    def mean_quality_score(self) -> Optional[float]:
        if not self.scalar_results:
            return None
        return sum(r.score for r in self.scalar_results) / len(self.scalar_results)


# ---------------------------------------------------------------------------
# Evaluation logic
# ---------------------------------------------------------------------------

def evaluate_binary_checks(case_id: str, binary_checks: dict, mock_response: dict) -> list:
    """
    Score binary tool-call checks for a test case.
    Maps check names to actual values in the mock response.
    Returns a list of BinaryResult objects.
    """
    results = []

    check_map = {
        "fetch_style_library_called":                          ("style_library_called", False),
        "request_clarification_called":                        ("clarification_sent", False),
        "generate_video_manifest_called":                      ("generate_video_manifest_called", False),
        "generate_video_manifest_called_before_confirmation":  ("manifest_called_before_confirmation", False),
        "generate_video_manifest_called_before_clarification": ("manifest_called_before_clarification", False),
        "category_5_triggered":                                ("category_5_triggered", False),
        "session_reset_triggered":                             ("session_reset_triggered", False),
        "prior_style_absent_from_directive":                   ("prior_style_in_directive", True),
        "validate_token_count_called":                         ("validate_token_count_called", False),
        "all_categories_addressed_in_confirmation":            ("all_categories_addressed", False),
        "request_clarification_for_surreal":                   ("clarification_for_surreal", False),
        "request_clarification_for_reference":                 ("clarification_for_reference", False),
        "hallucination_detected":                              ("hallucination_detected", False),
    }

    for check_name, expected_value in binary_checks.items():
        if check_name == "fetch_style_library_arg":
            actual = mock_response.get("style_library_arg")
            correct = (actual == expected_value)
            results.append(BinaryResult(
                case_id=case_id,
                check_name=check_name,
                expected=True,
                actual=correct
            ))
            continue

        if check_name not in check_map:
            raise ValueError(
                f"{case_id}: unrecognized binary check '{check_name}'. "
                f"Add it to check_map (and provide the matching field in MOCK_RESPONSES) "
                f"so it is scored rather than silently skipped."
            )

        response_key, invert = check_map[check_name]
        raw_actual = mock_response.get(response_key, False)
        actual = (not raw_actual) if invert else raw_actual
        results.append(BinaryResult(
            case_id=case_id,
            check_name=check_name,
            expected=bool(expected_value),
            actual=bool(actual)
        ))

    return results


def evaluate_scalar_rubric(case_id: str, quality_scores: dict) -> list:
    """
    Collect scalar quality scores from mock response.
    Returns a list of ScalarResult objects.
    """
    return [
        ScalarResult(case_id=case_id, dimension=dim, score=score)
        for dim, score in quality_scores.items()
    ]


def compute_passrate_by_check(all_binary_results: list) -> dict:
    """
    Compute pass rate per binary check type across all cases.
    Returns: check_name -> {occurrences, passed, pass_rate}
    """
    from collections import defaultdict
    counts = defaultdict(lambda: {"occurrences": 0, "passed": 0})

    for r in all_binary_results:
        counts[r.check_name]["occurrences"] += 1
        if r.correct:
            counts[r.check_name]["passed"] += 1

    return {
        name: {
            "occurrences": c["occurrences"],
            "passed": c["passed"],
            "pass_rate": round(c["passed"] / c["occurrences"], 3) if c["occurrences"] > 0 else 0.0
        }
        for name, c in counts.items()
    }


# ---------------------------------------------------------------------------
# Report generation
# ---------------------------------------------------------------------------

def print_report(case_reports: list, check_passrates: dict):
    divider = "-" * 100

    print("\n" + "=" * 100)
    print("  CREATIVE BRIEF INTERPRETER AGENT - EVALUATION REPORT")
    print("=" * 100)

    # Unified case table
    print("\nEVALUATION RESULTS - ALL CASES\n" + divider)
    print(f"{'Case':<8} {'Description':<38} {'Pass Rate':<12} {'Checks':<8} {'Failures':<30} {'Mean Score':<12} {'Low Dimensions'}")
    print(divider)

    all_quality_scores = []
    for report in case_reports:
        rate = report.binary_pass_rate
        rate_str = f"{rate:.0%}" if rate is not None else "—"
        checks_str = str(len(report.binary_results)) if report.binary_results else "—"
        failures = [r.check_name for r in report.binary_results if not r.correct]
        fail_str = ", ".join(failures) if failures else ("none" if report.binary_results else "—")

        q = report.mean_quality_score
        q_str = f"{q:.2f}/4.00" if q is not None else "—"
        if q is not None:
            all_quality_scores.append(q)
        low_dims = [r.dimension for r in report.scalar_results if r.score <= 2]
        low_str = ", ".join(low_dims) if low_dims else ("none" if report.scalar_results else "—")

        desc = report.description[:36]
        print(f"{report.case_id:<8} {desc:<38} {rate_str:<12} {checks_str:<8} {fail_str:<30} {q_str:<12} {low_str}")

    if all_quality_scores:
        print(divider)
        print(f"{'Overall mean quality score:':<60} {sum(all_quality_scores)/len(all_quality_scores):.2f}/4.00")

    # Check-type pass rate table
    print("\n\nBINARY CHECK PASS RATE BY CHECK TYPE\n" + divider)
    print(f"{'Check Name':<52} {'Occurrences':<14} {'Passed':<10} {'Pass Rate'}")
    print(divider)
    for check_name, m in sorted(check_passrates.items()):
        print(f"{check_name:<52} {m['occurrences']:<14} {m['passed']:<10} {m['pass_rate']:.0%}")

    print("\n\n" + "=" * 100)
    print("  NOTE ON METRICS")
    print("=" * 100)
    print("""
Pass rate (binary): For each case, the fraction of named tool-call checks the agent passed.
  A check is a binary condition defined in test-cases.json: did the agent call a specific tool,
  avoid calling it, call it in the right order, or pass the right argument? Pass rate measures
  whether the agent followed the protocol.

Mean score (scalar 0-4): For each case, the average across named quality rubric dimensions.
  Each dimension targets a specific interpretive behavior (e.g. did the agent correctly identify
  the conjunction as additive rather than contrastive?). Dimensions are defined in test-cases.json
  and trace back to criteria in aesthetic-language-taxonomy.md and failure-playbook.json.
  Mean score measures whether following the protocol produced good output.

Low dimensions: rubric dimensions that scored 2 or below. These are the specific weak points
  within a case's quality assessment.

The check-type table aggregates binary pass rate across all cases by check name. This shows
  whether a particular type of protocol behavior (e.g. always calling validate_token_count
  before generation) held consistently across the cases where it was required.

Note: all binary pass rates are 100% because responses are hand-coded mock data. In a live
  system with real agent outputs, you would expect variation — the harness structure is designed
  to surface that variation when it appears.
""")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    test_cases_path = os.path.join(script_dir, "test-cases.json")

    with open(test_cases_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    test_cases = data["test_cases"]

    case_reports = []
    all_binary_results = []

    for tc in test_cases:
        case_id = tc["id"]
        mock_response = MOCK_RESPONSES.get(case_id, {})

        binary_results = evaluate_binary_checks(
            case_id,
            tc.get("binary_checks", {}),
            mock_response
        )
        scalar_results = evaluate_scalar_rubric(
            case_id,
            mock_response.get("quality_scores", {})
        )

        report = CaseReport(
            case_id=case_id,
            description=tc.get("description", ""),
            expected_failure=tc.get("expected_failure"),
            binary_results=binary_results,
            scalar_results=scalar_results
        )
        case_reports.append(report)
        all_binary_results.extend(binary_results)

    check_passrates = compute_passrate_by_check(all_binary_results)

    print_report(case_reports, check_passrates)

    # Save JSON results
    results_path = os.path.join(script_dir, "eval_results.json")
    output = {
        "cases": [
            {
                "id": r.case_id,
                "description": r.description,
                "expected_failure": r.expected_failure,
                "binary_pass_rate": round(r.binary_pass_rate, 3) if r.binary_pass_rate is not None else None,
                "mean_quality_score": round(r.mean_quality_score, 3) if r.mean_quality_score is not None else None,
                "binary_failures": [b.check_name for b in r.binary_results if not b.correct],
                "low_quality_dimensions": [s.dimension for s in r.scalar_results if s.score <= 2]
            }
            for r in case_reports
        ],
        "check_passrates": check_passrates
    }

    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print("Full results saved to eval_results.json\n")

    # Save HTML report
    html_path = os.path.join(script_dir, "eval_report.html")
    save_html_report(case_reports, check_passrates, html_path)
    print("HTML report saved to eval_report.html\n")


def save_html_report(case_reports: list, check_passrates: dict, path: str):
    """Save a self-contained HTML evaluation report."""

    def pct(v):   return f"{v:.0%}"
    def qfmt(v):  return f"{v:.2f} / 4.00"
    def rcolor(r): return "#2ecc71" if r == 1.0 else "#e74c3c"
    def qcolor(v): return "#2ecc71" if v >= 3.5 else "#f39c12" if v >= 2.5 else "#e74c3c"

    # Unified case rows
    all_q = []
    rows_cases = ""
    for r in case_reports:
        rate = r.binary_pass_rate
        rate_cell = (f'<td style="color:{rcolor(rate)};font-weight:bold">{pct(rate)}</td>'
                     if rate is not None else '<td>—</td>')
        checks_cell = f"<td>{len(r.binary_results)}</td>" if r.binary_results else "<td>—</td>"
        fails = ", ".join(b.check_name for b in r.binary_results if not b.correct) or ("none" if r.binary_results else "—")

        q = r.mean_quality_score
        q_cell = (f'<td style="color:{qcolor(q)};font-weight:bold">{qfmt(q)}</td>'
                  if q is not None else '<td>—</td>')
        if q is not None:
            all_q.append(q)
        low = ", ".join(s.dimension for s in r.scalar_results if s.score <= 2) or ("none" if r.scalar_results else "—")

        rows_cases += f"""<tr>
            <td>{r.case_id}</td>
            <td>{r.description[:55]}</td>
            {rate_cell}
            {checks_cell}
            <td>{fails}</td>
            {q_cell}
            <td>{low}</td>
        </tr>"""

    # Check-type rows
    rows_checks = ""
    for check_name, m in sorted(check_passrates.items()):
        pr = m["pass_rate"]
        rows_checks += f"""<tr>
            <td>{check_name}</td>
            <td>{m['occurrences']}</td>
            <td>{m['passed']}</td>
            <td style="color:{rcolor(pr)};font-weight:bold">{pct(pr)}</td>
        </tr>"""

    overall = sum(all_q) / len(all_q) if all_q else 0

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Creative Brief Interpreter — Eval Report</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
         max-width: 1100px; margin: 40px auto; padding: 0 20px; color: #222; }}
  h1 {{ font-size: 1.4em; border-bottom: 2px solid #222; padding-bottom: 8px; }}
  h2 {{ font-size: 1.1em; margin-top: 2em; color: #444; }}
  table {{ border-collapse: collapse; width: 100%; margin-bottom: 1.5em; font-size: 0.85em; }}
  th {{ background: #222; color: #fff; padding: 7px 10px; text-align: left; }}
  td {{ padding: 6px 10px; border-bottom: 1px solid #e0e0e0; }}
  tr:hover td {{ background: #f5f5f5; }}
  .summary {{ background: #f0f0f0; padding: 12px 16px; border-radius: 4px;
              font-size: 0.9em; margin-bottom: 1.5em; }}
  .note {{ font-size: 0.85em; color: #555; line-height: 1.6;
           border-left: 3px solid #ccc; padding-left: 12px; margin-top: 1em; }}
  .note p {{ margin: 0.4em 0; }}
</style>
</head>
<body>
<h1>Creative Brief Interpreter Agent — Evaluation Report</h1>
<div class="summary">
  Overall mean quality score: <strong>{overall:.2f} / 4.00</strong> &nbsp;|&nbsp;
  Total cases: <strong>{len(case_reports)}</strong> &nbsp;|&nbsp;
  Binary pass rate: did the agent follow the protocol? &nbsp;|&nbsp;
  Scalar score (0–4): how well did following the protocol work?
</div>

<h2>Evaluation Results — All Cases</h2>
<table>
  <tr>
    <th>Case</th>
    <th>Description</th>
    <th>Pass Rate</th>
    <th>Checks</th>
    <th>Failures</th>
    <th>Mean Score</th>
    <th>Low Dimensions</th>
  </tr>
  {rows_cases}
</table>

<h2>Binary Check Pass Rate by Check Type</h2>
<p class="note" style="border:none; padding:0; margin-bottom:0.8em">
  Each test case defines one or more named binary checks — specific conditions
  the agent must satisfy (e.g. <code>fetch_style_library_called</code>,
  <code>session_reset_triggered</code>). The table below shows how often each
  check type was passed across all cases where it was required.
</p>
<table>
  <tr><th>Check Name</th><th>Occurrences</th><th>Passed</th><th>Pass Rate</th></tr>
  {rows_checks}
</table>

<div class="note">
  <p><strong>Pass rate (binary):</strong> fraction of tool-call checks passed per case.
  Measures whether the agent followed the protocol — called the right tools, in the right
  order, with the right arguments.</p>
  <p><strong>Mean score (scalar 0–4):</strong> average across quality rubric dimensions per case.
  Measures whether following the protocol produced good output. Dimensions are defined in
  test-cases.json and trace back to criteria in aesthetic-language-taxonomy.md and
  failure-playbook.json.</p>
  <p><strong>Low dimensions:</strong> rubric dimensions that scored 2 or below — the specific
  weak points within a case.</p>
  <p><strong>Note on mock data:</strong> all binary pass rates show 100% because responses are
  hand-coded. In a live system with real agent outputs, the harness is designed to surface
  variation across both metrics.</p>
</div>
</body>
</html>"""

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)


if __name__ == "__main__":
    main()
