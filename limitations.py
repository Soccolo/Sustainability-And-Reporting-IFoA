"""Peer-review notes and indicative emissions before a billable request."""

import streamlit as st

import analysis_core as core


PUBLIC_ONLY = (
    "Use only published material you have permission to share. Keep personal, "
    "confidential and pre-publication information out of uploads and pasted text. "
    "When you run the tool, it sends selected content to the providers you choose."
)
PRA_WARNING = (
    "Historical comparison only. CIRRA uses PRA SS3/19. "
    "[SS5/25](https://www.bankofengland.co.uk/prudential-regulation/publication/2025/december/enhancing-banks-and-insurers-approaches-to-managing-climate-related-risks-ss) "
    "replaced it on 3 December 2025. CIRRA cannot assess SS5/25."
)


def preview_emissions(models, groups, report_tokens, *, batch=False, drafting=False):
    """Model uncached requests by framework (by topic for drafting)."""
    records = []
    for stage, model in enumerate(models):
        config = core.get_model_config(model)
        for tokens in report_tokens:
            for count in groups:
                # Claude review stages split the work into groups of four.
                size = 4 if stage and config["provider"] == "anthropic" else count
                for start in range(0, count, size):
                    items = min(size, count - start)
                    records.append({
                        "model": model,
                        "input_tokens": tokens + 500 + items * (600 if stage == 2 else 100),
                        "output_tokens": items * (500 if drafting else 250),
                        "service_tier": None if batch else config.get("service_tier"),
                    })
    return core.estimate_usage_emissions(records)


def show_preview(models, groups, page_counts=(), *, text="", vision_limit=0,
                 batch=False, drafting=False):
    if not groups or not all(groups) or any(pages < 1 for pages in page_counts):
        return
    tokens = [
        600 * pages + 1000 * min(pages, vision_limit) for pages in page_counts
    ] or [(len(text) + 3) // 4]
    base = preview_emissions(models[:2], groups, tokens, batch=batch, drafting=drafting)
    estimate = f"**Estimated emissions before running** · {base['co2e_g']:.2g} g CO₂e"
    if len(models) == 3:
        full = preview_emissions(models, groups, tokens)
        estimate += f" with agreement throughout, {full['co2e_g']:.2g} g if every item needs senior review"
    elif len(tokens) == 2:
        estimate += " for both reports combined"
    st.markdown(estimate)
    st.caption(
        "Illustrative electricity estimate. Actual usage can vary substantially with "
        "text density, images, reasoning, caching and retries. See Limitations & TAS 100."
    )


# Publication dates identify the reference texts, not a certification of the mapping.
SOURCES = {
    "TCFD": ("Final recommendations", "Jun 2017"),
    "TNFD": ("Recommendations v1.0", "Sep 2023"),
    "PRA": ("SS3/19 · superseded", "Apr 2019"),
    "IFRS S1": ("General sustainability-related disclosures", "Jun 2023"),
    "IFRS S2": ("Climate-related disclosures", "Jun 2023"),
    "TPT": ("Disclosure Framework", "Oct 2023"),
    "BMA": ("Management of Climate Change Risks for Commercial Insurers", "Mar 2023"),
    "MAS": ("Environmental Risk Management Guidelines for Insurers", "Dec 2020"),
    "ESRS E1": ("Climate change · EU 2023/2772", "Jul 2023"),
    "ESRS E4": ("Biodiversity and ecosystems · EU 2023/2772", "Jul 2023"),
    "OSFI": ("Guideline B-15 · Climate Risk Management, original issue", "Mar 2023"),
    "SBTi": ("Financial Institutions Net-Zero Standard v1.0", "Jul 2025"),
    "PSI": ("Principles for Sustainable Insurance", "Jun 2012"),
}


def render_tab(requirements, urls):
    st.header("Limitations & TAS 100")
    st.markdown(
        "Use CIRRA to **find possible disclosure gaps**. Check each material finding "
        "against the original report and the rules that apply to the organisation "
        "and reporting period. A coverage score cannot establish compliance or provide assurance."
    )
    st.warning(PUBLIC_ONLY)
    st.subheader("How to read a result")
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown(
            "**What counts as evidence?**\n\n"
            "The model sees the selected text and, where enabled, a limited set of page "
            "images. Scans, tables and cross-references can be missed. For pasted text, "
            "page numbers indicate text sections. Check quotes and figures at source. "
            "A missing disclosure may simply be on another page."
        )
    with right:
        st.markdown(
            "**What does the percentage mean?**\n\n"
            "CIRRA gives each resolved requirement equal weight. Covered scores 1, "
            "partly covered ½ and uncovered 0. The mean gives framework coverage. "
            "For example, one of each gives 50%. Check provisional items separately "
            "and consider materiality before prioritising gaps."
        )

    st.subheader("Consistency across repeated runs")
    left, right = st.columns(2, gap="large")
    with left:
        rows = []
        for framework in sorted(requirements, key=lambda name: name != "TCFD"):
            consistency = "~100%" if framework == "TCFD" else "Not reported"
            rows.append(f"| {framework} | {consistency} |")
        st.markdown(
            "| Framework | Consistency |\n| --- | ---: |\n" + "\n".join(rows)
        )
        st.caption(
            "The developer estimated TCFD consistency from repeated manual tests on "
            "a large multinational insurer’s sustainability report of approximately 100 pages."
        )
    with right:
        st.markdown(
            "**How to interpret the estimate**\n\n"
            "Consistency describes how closely results agree when the same report "
            "is assessed repeatedly. The TCFD estimate applies to one report. "
            "It does not measure disclosure coverage or the accuracy of the findings. "
            "Results may vary across reports, models and settings."
        )
        st.markdown(
            "**Separate software check**\n\n"
            "In 100 offline runs, CIRRA extracted a synthetic 95-page PDF and matched "
            "three fixed verdicts to the same requirements, even when their order changed. "
            "This checks extraction and scoring only. No live model was involved."
        )
        st.markdown(
            "**What still needs checking?**\n\n"
            "Two runs can give the same overall score even when individual verdicts "
            "change. Compare each verdict and its cited evidence across runs, then "
            "check the findings against an independent expert assessment."
        )

    st.subheader("Climate impact")
    st.markdown(
        "**About 3 kg CO₂e for recorded development AI use**\n\n"
        "Five sessions from July to November 2026 give an estimated 7.6 kWh "
        "and a sensitivity range of **1–6 kg CO₂e**. This covers part of the "
        "work towards v1.0. The full development footprint is unknown. "
        "No carbon credits have been deducted."
    )

    with st.expander("How the development and run estimates differ"):
        st.markdown("""
**Development.** The developer supplied rounded usage totals for work involving
Claude Opus 4.6, 5 and 5.5 and Fable 5. We use the same assumptions across models
because the totals do not separate them.

| Token type | Tokens | Assumed Wh per 1,000 | Electricity |
| --- | ---: | ---: | ---: |
| Generated output | 804,000 | 1.5 | 1.21 kWh |
| Cache writes | 7,140,000 | 0.15 | 1.07 kWh |
| Cache reads | 285,900,000 | 0.015 | 4.29 kWh |

The unrounded sum is 6.5655 kWh. Allowing 15% for data-centre overhead and
assuming 0.38 kg CO₂e/kWh gives **2.87 kg CO₂e**. Varying output energy from
0.6 to 3 Wh per 1,000 tokens and scaling both input rates proportionally gives
1.15–5.74 kg. These are scenarios, not provider measurements. Cache reads
account for about 65% of the central estimate. One session may include unrelated
work. Unrecorded activity, device power, hosting, training and hardware
manufacture are excluded. We make no offset or neutrality claim.

**Your run.** The preview uses CIRRA's model-specific electricity
estimates and a [US grid proxy](https://www.epa.gov/system/files/documents/2025-06/summary_tables_rev2.pdf)
of 349.7 g CO₂e/kWh. It assumes 600 text tokens
per PDF page or one token per four pasted characters. With vision it allows
1,000 extra tokens per page up to 30 pages for analysis or 20 per comparison
report. Each request allows 500 fixed tokens plus 100 input and 250 output
tokens per requirement. Senior review allows 600 input tokens per item and
drafting allows 500 output tokens per item. The preview assumes no retries
or cache savings. Analysis and comparison results use reported token counts.

The Framework Map reuses precomputed text similarities without calling a
language model. To reduce usage, select only relevant frameworks and pages,
keeping any cross-referenced evidence in scope.
""")

    with st.expander("Model review, data protection and remaining risks"):
        st.markdown("""
**Single model.** One model assesses each requirement. It can invent evidence,
misread numbers or favour familiar wording. Confidence is the model's own
judgement. Check even high-confidence findings that matter.

**Reviewed cascade.** A different model reads the report without seeing the
analyst's verdict. Both models may share a provider or a blind spot. A senior
model considers disagreements. Three-way disagreements and incomplete reviews
are provisional and excluded from the coverage calculation. Resolve these
and low-confidence items manually. Check every statement in a draft.

**Data protection.** Uploaded files and pasted text reach the app server.
When you run an analysis, comparison or draft, text and any selected images
are sent to the relevant API providers. Retention, training and batch handling
depend on your agreement and settings.
[Opus 5.6](https://platform.claude.com/docs/en/models/opus-5-6/migration-guide)
requires 30-day retention unless your organisation qualifies for zero data retention.
Check
[Anthropic](https://privacy.claude.com/en/articles/7996875-can-you-delete-data-that-i-sent-via-api)
and [OpenAI](https://platform.openai.com/docs/guides/your-data) terms before use.
Keep exports secure as they can contain report extracts.
""")

    with st.expander("TAS 100 Principle 5 · model controls and peer review"):
        st.markdown("""
We treat CIRRA as a model for this review. Practitioners must decide whether
their work falls within [TAS 100 v2.0](https://www.frc.org.uk/library/standards-codes-policy/actuarial/tas-100/)
and what controls are proportionate to the consequences of error. This mapping
does not certify compliance. The tool supports disclosure review. It cannot
determine financial actions or regulatory obligations.

| Provision | What to check before relying on results |
| --- | --- |
| P5.1 · Understanding | Confirm that the selected requirements, model capability, evidence and scoring method suit the intended use. Test published reports against independent expert assessments. |
| P5.2 · Governance | Record the workbook, code revision, models, settings, tests and exceptions. Obtain a second Working Party member's review and Chair sign-off before release. |
| P5.3 · Bias | Compare false gaps and missed gaps by framework, sector, language and document format. Quantify material differences against expert labels. |
| P5.4 · Limitations | Recheck omissions, citations and disputed labels. Test how changes affect conclusions and disclose any remaining uncertainty. Withhold conclusions where evidence is insufficient. |
| P5.5 · Material actions | CIRRA does not simulate management actions. If stakeholders require their effects, assess those separately before using the results. |

**Outstanding validation.** For repeated live runs, fix the published report,
pages, model version, framework snapshot and settings. Compare each requirement
and the overall score, record failures and review changed citations. Separately,
compare classifications with expert judgements. Consistent answers can still be wrong.
""")

    with st.expander("Framework versions and selection judgements"):
        st.warning(PRA_WARNING)
        st.markdown(
            "The Working Party uses judgement to select, split and group disclosures. "
            "Check the original wording and any amendments. CIRRA does not cover SFDR."
        )
        rows = []
        for framework, topics in requirements.items():
            title, date = SOURCES.get(framework, ("Edition to verify", "Unknown"))
            count = sum(map(len, topics.values()))
            name = f"[{framework}]({urls[framework]})" if framework in urls else framework
            rows.append(f"| {name} | {title} | {date} | {count} |")
        st.markdown(
            "| Framework | Reference text | Issue date | Requirements |\n"
            "| --- | --- | --- | ---: |\n" + "\n".join(rows)
        )
        st.caption(
            "Dates identify reference publications. The workbook has no edition field. "
            "Reviewers should confirm each mapping and any subsequent amendments before release."
        )
