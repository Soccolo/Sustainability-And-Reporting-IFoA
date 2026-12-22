"""Opt-in, billable TCFD repeatability check. See README before running."""

import argparse
import json
import os
from pathlib import Path

import analysis_core as core


def check_runs(runs, pages, requirements, names, refs, api_key):
    text = core.format_report_text(pages)
    expected = sum(map(len, requirements["TCFD"].values()))
    for run in range(1, runs + 1):
        results, summaries, usage = core.analyze_report(
            report_text=text, report_pages=pages, selected_frameworks=["TCFD"],
            framework_requirements=requirements, framework_full_names=names,
            requirement_refs=refs, model_id=core.HAIKU_MODEL, api_key=api_key,
            use_batch=False,
        )
        verdicts = {r["requirement_id"]: r["classification"] for r in results}
        evidence = {r["requirement_id"]: r["relevant_extracts"] for r in results}
        if not expected or len(results) != expected or len(verdicts) != expected:
            raise ValueError(f"Incomplete or duplicate results in run {run}")
        if run == 1:
            first_verdicts, first_evidence = verdicts, evidence
        if verdicts.keys() != first_verdicts.keys():
            raise ValueError(f"Requirement IDs changed in run {run}")
        records = usage["usage_records"]
        yield {
            "run": run, "score": summaries["TCFD"]["avg_score"],
            "verdicts": verdicts,
            "changed_verdicts": [k for k in verdicts if verdicts[k] != first_verdicts[k]],
            "changed_extracts": [k for k in evidence if evidence[k] != first_evidence[k]],
            "estimated_usd": core.estimate_usage_cost(records)[0],
            "estimated_co2e_g": core.estimate_usage_emissions(records)["co2e_g"],
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public_pdf", type=Path, help="Published PDF authorised for sharing with Anthropic")
    parser.add_argument("--live-runs", type=int, required=True, help="2 to 100 paid analyses")
    args = parser.parse_args()
    if not 2 <= args.live_runs <= 100:
        parser.error("Choose 2 to 100 live runs")
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        parser.error("Set ANTHROPIC_API_KEY for this billable test")

    from streamlit_app import FRAMEWORK_FULL_NAMES, load_framework_requirements

    requirements, refs = load_framework_requirements()
    with args.public_pdf.open("rb") as source:
        pages = core.extract_pdf_pages(source, include_vision=True)
    if not pages or not requirements.get("TCFD"):
        parser.error("A non-empty report and the TCFD workbook entries are required")
    print(json.dumps({"model": core.HAIKU_MODEL, "pages": len(pages),
                      "framework": "TCFD", "requested_runs": args.live_runs}), flush=True)
    for result in check_runs(args.live_runs, pages, requirements, FRAMEWORK_FULL_NAMES, refs, key):
        print(json.dumps(result), flush=True)
