
# CIRRA

**Climate Intelligence for Reporting Readiness and Alignment.** A Streamlit application for assessing sustainability reports against multiple
reporting frameworks with Anthropic Claude or OpenAI GPT models.

## Models and pricing

Users can choose either a single model (Claude Haiku 5.5, GPT-6 Luna,
or GPT-6.2 Sol) or configure all three roles in the optional reviewed
cascade:

1. **Analyst:** Claude Haiku 5.5 or GPT-6 Luna performs the
   initial assessment.
2. **Reviewer:** GPT-6 Luna, Claude Haiku 5.5, GPT-6.1 Terra,
   or Claude Sonnet 5.6 assesses every requirement independently. It reads the report itself and
   never sees the analyst's verdict, evidence or rationale, so agreement is
   independent confirmation rather than the reviewer following the analyst.
3. **Senior reviewer:** GPT-6.2 Sol or Claude Opus 5.6 reviews only requirements
   where analyst and reviewer assign different classifications. GPT-6.2 Sol, the
   default, always runs in OpenAI Fast mode at medium reasoning effort.

The analyst and reviewer must differ, as must the reviewer and senior reviewer.
These rules are enforced in both the UI and analysis engine. Single-model runs
never silently switch to a differently priced fallback.

The Report Drafter offers Claude Sonnet 5.6 and Haiku 5.5.
[OpenAI](https://developers.openai.com/api/docs/pricing/) and
[Anthropic](https://platform.claude.com/docs/en/about-claude/pricing)
list prices below are USD per million tokens as of 22 December 2026.

| Model | Standard input / output | Cache read / write | Batch input / output |
| --- | ---: | ---: | ---: |
| Claude Haiku 5.5† | $0.10 / $0.50 | $0.01 / $0.125 | $0.05 / $0.25 |
| GPT-6 Luna | $0.10 / $0.50 | $0.01 / $0.125 | $0.05 / $0.25 |
| GPT-6.1 Terra | $1 / $5 | $0.05 / $1.25 | $0.50 / $2.50 |
| Claude Sonnet 5.6 | $2 / $10 | $0.10 / $2.50 | $1 / $5 |
| Claude Opus 5.6 | $4 / $20 | $0.20 / $5 | $2 / $10 |
| GPT-6.2 Sol, Fast mode* | $4 / $20 | $0.20 / $5 | $1 / $5 |

\* GPT-6.2 Sol's standard rates are $2 / $10 (cache $0.10 / $2.50). The app
requests Fast mode (`service_tier: "fast"`), which OpenAI bills at twice the
standard rates, except for Batch API runs, which always use batch pricing. Each cost is taken from the tier the response reports: OpenAI
can downgrade Fast mode requests to standard processing under its ramp-rate
limits, and those report `service_tier: "default"` and are costed at standard
rates.

† Haiku 5.5 rates apply to prompts up to 100,000 tokens. Larger prompts are
billed at 5× for the whole request: $0.50 / $2.50, cache $0.05 / $0.625, batch
$0.25 / $1.25. Cache reads and writes count towards the threshold. Haiku 5.5
uses a newer tokenizer that counts the same text as about 30% more tokens than
Haiku 4.5. It does not accept a temperature setting, so it runs with adaptive
thinking and the app sends no temperature to any model.

Haiku 5.5 replaced Haiku 4.5, which is no longer selectable. Haiku 4.5 stays
priced ($1 / $5) as a legacy model so earlier results and pending batches still
cost correctly.

Sonnet 5.6 and Opus 5.6 use adaptive thinking. Check the
[Opus 5.6 retention requirements](https://platform.claude.com/docs/en/models/opus-5-6/migration-guide)
before use. Vision tokenisation differs by provider, and reasoning tokens are
included in billed output. GPT requests above 272,000 prompt tokens are billed
at OpenAI's long-context rates (2× input and cache, 1.5× output, for the whole
request). Among Claude models only Haiku 5.5 has a long-context premium. The
application calculates an estimated run cost from the usage returned by each provider.

The catalogue retains historical prices for GPT-5.6 Luna, Terra and Sol,
GPT-6 Sol and Claude Opus and Sonnet 5 and 5.5. Earlier results and pending
batches keep their original model IDs.

## Limitations and peer review

Open **Limitations & TAS 100** for the framework register, data-handling
precautions, development estimate and model review checklist. The workbook
uses historical PRA SS3/19. It does not assess its replacement SS5/25 or SFDR.
This tab documents review needs and does not certify TAS compliance.

The offline regression test replays fixed verdicts 100 times on a synthetic
95-page PDF. It checks extraction, matching and scoring only.

### Optional live repeatability check

The following command **sends the entire PDF, including selected page images,
to Anthropic and incurs charges**. Use an authorised published report and set
`ANTHROPIC_API_KEY` in the environment. Start with two runs to inspect cost
and usage before considering a larger sample.

```bash
python repeatability.py published-report.pdf --live-runs 2
```

The check uses TCFD, the app's Haiku model, vision and standard requests.
It prints a JSON header and one record per completed run. Save the report
edition, code revision, date and output with the review record. Record any
failure and the number completed. A failure stops the check. For a 100-run
study, use `--live-runs 100` only after agreeing the budget.

Compare runs 2 onward with run 1. Count exact label matches across all
requirements, inspect changed IDs and extracts, and report the score range.
The score runs from 0 to 1. Changed extracts include wording or ordering
changes. Check accuracy separately against independent human assessments.

## Estimated CO2 emissions

All three report tools show a planning estimate before submission. The
preview uses page and requirement counts or pasted text length. The
Limitations tab lists the token assumptions. The cascade shows both no
disagreements and full senior review. Development uses a separate five-session
estimate with different energy and grid assumptions.

Every analysis and comparison shows an estimate of the electricity used to
serve its API requests and the resulting operational emissions, next to the
cost. The estimate is location-based. Model training, hardware manufacturing,
and water use are outside its boundary. Providers do not publish per-model
energy figures, so the estimate is built from published research:

- **Electricity per output token** is `0.1 + 0.003 × active parameters
  (billions)` Wh per 1,000 tokens. This line is fitted to the production-serving
  estimates of Oviedo et al. (2026), which include whole-server power and
  data-centre overhead (PUE). Those estimates are Mixtral 8x22B 0.06 Wh, Llama
  3.1 70B 0.09 Wh, and Llama 3.1 405B 0.39 Wh per query of about 300 output
  tokens.
- **Active parameters** come from EcoLogits' published ranges, taking the
  geometric midpoint. CIRRA uses the GPT-5.6 Luna, Terra and Sol estimates
  as proxies for their current versions. It uses Claude Opus 5, Sonnet 5
  and Haiku 4.5 for the corresponding Claude models.
- **Prompt tokens** count as 0.2 of an output token, because they are processed
  in parallel. This matches both providers' 5:1 output-to-input price ratio.
  **Cache reads** skip recomputation and count as 0.02. Attention work grows
  with context, so energy per token rises linearly with prompt length, reaching
  +100% for prompt tokens and +50% for output tokens at 272,000 tokens.
- **Fast mode** requests count double. This is a conservative assumption: Fast
  mode buys extra accelerator time per token, reflected in its 2× price. Batch
  requests use the same factors as standard requests.
- **Electricity is converted** at 349.7 g CO2e/kWh, the US average total output
  emission rate in EPA eGRID2023 (770.9 lb CO2e/MWh).
- **The plausible range** shown runs from a third of to three times the central
  figure. It reflects uncertainty in model size, hardware generation, idle
  capacity, and data-centre location.

The per-model factors in use are listed in the app under "How the cost and CO2
estimates are calculated". Sources: Oviedo et al. (2026), "Energy use of AI
inference, efficiency pathways, and test-time scaling", *Joule*
([arXiv:2509.20241](https://arxiv.org/abs/2509.20241));
[EcoLogits](https://ecologits.ai) model parameter estimates;
[EPA eGRID2023 summary data](https://www.epa.gov/egrid/summary-data).

## Accuracy and scale features

- **Vision-aware PDF analysis:** PyMuPDF retains PDF page numbers and renders up
  to 30 visually dense, drawing-heavy, or scanned pages as JPEGs. The selected
  model receives those page images alongside page-tagged extracted text, so
  charts and image-based tables can contribute evidence.
- **Confidence flags:** every requirement verdict includes `high`, `medium`, or
  `low` confidence plus a reason. Low-confidence verdicts are sorted into a
  human-review queue and included in the Excel export.
- **Complete-result checks:** stable requirement IDs are reconciled against the
  requested framework set, preventing omitted, duplicated, or rewritten model
  results from silently changing the coverage score.
- **Selective cross-model review:** the optional cascade records every model's
  verdict and rationale. Analyst/reviewer agreements are accepted without
  calling the senior reviewer; disagreements are sent for adjudication. Three
  different classifications are flagged for human review and excluded from
  coverage percentages rather than presented as model agreement.
- **Provider-aware batches:** independent framework requests use Anthropic
  Message Batches for Haiku or OpenAI Batch for Luna and Sol. Results are
  matched through unique `custom_id` values even when returned out of order.
  Failed or malformed items retry individually with the same selected model,
  oversized multimodal payloads fall back safely, and usage reflects the 50%
  batch discount.
- **Page citations:** extracted evidence is requested in `[Page N] quote` format.

Vision is on by default and batch processing is off by default; both can be
switched in the Report Analyser UI.
Provider batches can take up to 24 hours; the current UI waits for up to one
hour, retains the provider, model, batch ID, and analysis context in the
Streamlit session, and offers a resume action without resubmitting. Closing or
losing the Streamlit session can still lose that local resume reference, and
batch inputs and outputs remain subject to the selected provider's API data
retention policies.

The reviewed cascade deliberately uses standard API requests because later
stages depend on earlier results, while the current resume mechanism safely
tracks only one provider batch. Cascade mode is therefore slower and normally
costs more than a single-model run, but it avoids re-submitting completed review
stages. The app requests only the provider keys required by the selected roles.
When an OpenAI key permits the Models endpoint, access to every selected OpenAI
model is checked before billable generation starts. Restricted keys that cannot
read Models are validated by the first actual Responses request instead. If a
later review stage has a recoverable transient or response-reconciliation
failure, earlier results and recorded usage are retained as provisional
human-review items instead of being silently discarded. Authentication and
permanent request errors remain fatal so they cannot be mistaken for model
verdicts.

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

Set `ANTHROPIC_API_KEY` and/or `OPENAI_API_KEY` in Streamlit secrets, or enter
the key for each selected provider in the application. API usage is billed
directly to the account associated with those keys.

Run the core regression tests without making API calls:

```bash
python -m unittest discover -s tests -v
```
