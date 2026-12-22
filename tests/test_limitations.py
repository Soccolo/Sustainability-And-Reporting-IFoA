import unittest
from unittest.mock import patch

import analysis_core as core
from limitations import preview_emissions
from repeatability import check_runs


class RepeatabilityTests(unittest.TestCase):
    def test_same_score_can_hide_changed_verdicts(self):
        def response(labels):
            results = [
                dict(requirement_id=str(i), classification=label, relevant_extracts=[label])
                for i, label in enumerate(labels)
            ]
            return results, {"TCFD": {"avg_score": 0.5}}, {"usage_records": []}

        labels = core.ALL_CLASSIFICATIONS
        with patch.object(core, "analyze_report", side_effect=[
            response(labels), response(reversed(labels)), response(labels[:2]),
        ]):
            runs = check_runs(3, [], {"TCFD": {"Topic": labels}}, {}, {}, "unused")
            self.assertEqual(next(runs)["changed_verdicts"], [])
            second = next(runs)
            self.assertEqual(second["changed_verdicts"], ["0", "2"])
            self.assertEqual(second["changed_extracts"], ["0", "2"])
            with self.assertRaisesRegex(ValueError, "run 3"):
                next(runs)


class PreviewTests(unittest.TestCase):
    def test_comparison_sums_both_reports_and_batch_omits_fast_mode(self):
        models = (core.SOL_MODEL,)
        single = preview_emissions(models, [11, 14], [5000])
        pair = preview_emissions(models, [11, 14], [5000, 5000])
        batch = preview_emissions(models, [11, 14], [5000], batch=True)
        self.assertGreater(single["co2e_g"], 0)
        self.assertAlmostEqual(pair["co2e_g"], 2 * single["co2e_g"])
        self.assertAlmostEqual(single["co2e_g"], 2 * batch["co2e_g"])

    def test_full_review_adds_senior_calls_and_drafts_allow_more_output(self):
        roles = (core.LUNA_MODEL, core.HAIKU_MODEL, core.OPUS_MODEL)
        base = preview_emissions(roles[:2], [5], [1000])
        full = preview_emissions(roles, [5], [1000])
        senior = core.estimate_usage_emissions([
            dict(model=core.OPUS_MODEL, input_tokens=3900, output_tokens=1000),
            dict(model=core.OPUS_MODEL, input_tokens=2100, output_tokens=250),
        ])
        self.assertAlmostEqual(full["energy_wh"] - base["energy_wh"], senior["energy_wh"])
        draft = preview_emissions(roles[:1], [5], [1000], drafting=True)
        analysis = preview_emissions(roles[:1], [5], [1000])
        self.assertGreater(draft["energy_wh"], analysis["energy_wh"])
