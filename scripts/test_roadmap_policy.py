"""Exercise rejection/acceptance of release policy and progress inconsistencies."""
from pathlib import Path
import re
import unittest

from roadmap_policy import validate_current_roadmap, validate_policy

ROOT = Path(__file__).resolve().parents[1]


class HistoricalRoadmapPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = (ROOT / "README.md").read_text(encoding="utf-8")
        # Preserve the original scope/progress regression scenarios in the archive.
        cls.current_roadmap = (ROOT / "docs/archive/ROADMAP-2026-10-09.md").read_text(encoding="utf-8")
        # Stable kickoff fixture: later stage updates must not change these scenarios.
        cls.roadmap = cls.current_roadmap
        for row in re.findall(r"^\| R\d+ \|.*$", cls.roadmap, re.M):
            fields = row.split("|")
            stage = fields[1].strip()
            fields[3] = " In progress " if stage == "R0" else " Not started "
            fields[6] = " Not completed "
            fields[7] = " [R0 execution record](#r0-execution-record) " if stage == "R0" else " Not recorded "
            cls.roadmap = cls.roadmap.replace(row, "|".join(fields))
        cls.roadmap = re.sub(r"^- Implementation:.*$", "- Implementation: **In progress**; **0 of 9 correction stages completed**.", cls.roadmap, flags=re.M)
        cls.roadmap = re.sub(r"^- Active implementation stage:.*$", "- Active implementation stage: **R0**.", cls.roadmap, flags=re.M)
        cls.roadmap = re.sub(r"^- Next implementation stage:.*$", "- Next implementation stage: **R1 — Adaptive discovery**.", cls.roadmap, flags=re.M)
        for row in re.findall(r"^\| R9\.\d+ \|.*$", cls.roadmap, re.M):
            fields = row.split("|")
            fields[3], fields[5] = " Not started ", " Not recorded "
            cls.roadmap = cls.roadmap.replace(row, "|".join(fields))

    def rejected(self, text, expected, readme=None):
        errors = validate_policy(self.readme if readme is None else readme, text)
        self.assertTrue(any(expected in error for error in errors), errors)

    def test_current_policy_passes(self):
        self.assertEqual(validate_policy(self.readme, self.current_roadmap), [])
        self.assertEqual(validate_policy(self.readme, self.roadmap), [])

    def test_exception_cannot_be_removed_or_expanded(self):
        for before, after in (
            ("Authorized for R0–R8 only.", "Authorized for all development."),
            ("- visual approval;", "- payment processing;"),
            ("- safe parametric appearance management.", "- safe parametric appearance management.\n- new Product Types;"),
        ):
            with self.subTest(after=after):
                text = self.roadmap.replace(before, after)
                self.assertTrue(text != self.roadmap, "Scope mutation did not change the fixture")
                self.assertTrue(validate_policy(self.readme, text))

    def test_historical_completion_is_preserved(self):
        text = self.roadmap.replace("**Status:** Completed", "**Status:** Planned", 1)
        self.rejected(text, "must remain Completed")

    def test_readme_preserves_navigation_to_canonical_policy(self):
        for before in ("stability", "[Roadmap](ROADMAP.md)", "[Contributing](CONTRIBUTING.md)"):
            text = self.readme.replace(before, "Removed")
            self.assertNotEqual(text, self.readme)
            self.rejected(self.roadmap, "README project-status navigation missing", readme=text)

    def test_readme_does_not_duplicate_internal_stage_policy(self):
        for text in (self.readme + "\n## Feature freeze\nInternal exception rules.\n",
                     self.readme.replace("The current focus", "R0 and R9.6 completed. The current focus")):
            self.assertNotEqual(text, self.readme)
            self.rejected(self.roadmap, "internal stage/authority", readme=text)

    def test_tracker_rejects_missing_duplicate_and_invalid_stages(self):
        row = next(line for line in self.roadmap.splitlines() if line.startswith("| R1 |"))
        fields = row.split("|")
        fields[3] = " Almost done "
        for text in (
            self.roadmap.replace("| R8 |", "| R9 |", 1),
            self.roadmap.replace("| R8 |", "| R7 |", 1),
            self.roadmap.replace(row, "|".join(fields)),
        ):
            self.assertTrue(text != self.roadmap, "Tracker mutation did not change the fixture")
            self.assertTrue(validate_policy(self.readme, text))

    def test_counter_and_active_stage_must_match_tracker(self):
        for pattern, replacement, expected in (
            (r"\*\*\d+ of 9 correction stages completed\*\*", "**8 of 9 correction stages completed**", "completed count"),
            (r"Active implementation stage: \*\*(?:None|R\d+)\*\*", "Active implementation stage: **R8**", "Active implementation stage"),
        ):
            text = re.sub(pattern, replacement, self.roadmap, count=1)
            self.rejected(text, expected)

    def test_completion_requires_date_and_evidence(self):
        row = next(line for line in self.roadmap.splitlines() if line.startswith("| R1 |"))
        fields = row.split("|")
        fields[3], fields[6], fields[7] = " Completed ", " Not completed ", " Not recorded "
        text = self.roadmap.replace(row, "|".join(fields))
        count = sum("| Completed |" in line for line in text.splitlines() if re.match(r"\| R\d+ \|", line))
        text = re.sub(r"\*\*\d+ of 9 correction stages completed\*\*", f"**{count} of 9 correction stages completed**", text, count=1)
        self.rejected(text, "R1: completion needs a dated evidence link")

    def test_completion_with_date_and_evidence_is_accepted(self):
        row = next(line for line in self.roadmap.splitlines() if line.startswith("| R0 |"))
        fields = row.split("|")
        fields[3], fields[6], fields[7] = " Completed ", " 2026-10-04 ", " [R0 execution record](#r0-execution-record) "
        text = self.roadmap.replace(row, "|".join(fields))
        text = re.sub(r"Active implementation stage: \*\*(?:None|R\d+)\*\*", "Active implementation stage: **None**", text, count=1)
        text = re.sub(r"\*\*\d+ of 9 correction stages completed\*\*", "**1 of 9 correction stages completed**", text, count=1)
        self.assertEqual(validate_policy(self.readme, text), [])

    def test_out_of_order_completion_is_rejected(self):
        row = next(line for line in self.roadmap.splitlines() if line.startswith("| R8 |"))
        fields = row.split("|")
        fields[3], fields[6], fields[7] = " Completed ", " 2026-10-04 ", " [Evidence](#r0-execution-record) "
        text = self.roadmap.replace(row, "|".join(fields))
        self.rejected(text, "R8: prerequisites must be Completed")

    def test_next_stage_must_match_tracker(self):
        text = re.sub(r"Next implementation stage: \*\*R\d+", "Next implementation stage: **R8", self.roadmap, count=1)
        self.rejected(text, "Next implementation stage")

    def test_history_limitations_and_frozen_product_boundary_are_preserved(self):
        self.rejected(self.roadmap.replace("did not independently execute", "independently executed"), "Historical evaluation limitations")
        self.rejected(self.roadmap + "\n## Future Product Types\n", "must not advertise future Product Types")

    def test_r9_exception_is_separate_and_bounded(self):
        for before, after, expected in (
            ("**Separate R9 exception:** Optional Material Design only.",
             "**Separate R9 exception:** All styles and libraries.", "Separate R9 stabilization"),
            ("- optional Material activation and routing;", "- framework migration;", "Separate R9 scope"),
            ("- bounded behavioral/rendered evaluation and candidate readiness.",
             "- bounded behavioral/rendered evaluation and candidate readiness.\n- any capability;", "Separate R9 scope"),
            ("**R9 kickoff:** Authorized local R9.1 implementation on 2026-10-06 after accepted R7/R8.",
             "**R9 kickoff:** Inherited old merge permission.", "Separate R9 stabilization"),
        ):
            self.rejected(self.current_roadmap.replace(before, after), expected)

    def test_r9_cannot_start_before_accepted_corrections(self):
        row = next(line for line in self.current_roadmap.splitlines() if line.startswith("| R8 |"))
        fields = row.split("|")
        fields[3] = " Not started "
        self.rejected(self.current_roadmap.replace(row, "|".join(fields)), "accepted R7/R8")

    def test_r9_package_identity_status_order_and_evidence(self):
        row = next(line for line in self.current_roadmap.splitlines() if line.startswith("| R9.1 |"))
        fields = row.split("|")
        fields[3], fields[5] = " Completed ", " [Undated evidence](#r91-execution-record--2026-10-06) "
        for text, expected in (
            (self.current_roadmap.replace("| R9.6 |", "| R9.5 |", 1), "R9 package tracker"),
            (self.current_roadmap.replace(row, "|".join(fields)), "completion needs valid dated"),
        ):
            self.rejected(text, expected)
        row = next(line for line in self.current_roadmap.splitlines() if line.startswith("| R9.6 |"))
        fields = row.split("|")
        fields[3], fields[5] = " In progress ", " [Execution](#record) "
        text = self.current_roadmap.replace(row, "|".join(fields))
        # Keep this negative prerequisite scenario stable after R9.5 completion.
        prerequisite = next(line for line in text.splitlines() if line.startswith("| R9.5 |"))
        prerequisite_fields = prerequisite.split("|")
        prerequisite_fields[3], prerequisite_fields[5] = " Not started ", " Not recorded "
        self.rejected(text.replace(prerequisite, "|".join(prerequisite_fields)), "prerequisite packages")

    def test_r9_overall_cannot_complete_early(self):
        row = next(line for line in self.current_roadmap.splitlines() if line.startswith("| R9 |"))
        fields = row.split("|")
        fields[3], fields[6] = " Completed ", " 2026-10-06 "
        text = self.current_roadmap.replace(row, "|".join(fields))
        # Preserve a genuinely unfinished prerequisite after all packages complete.
        package = next(line for line in text.splitlines() if line.startswith("| R9.6 |"))
        package_fields = package.split("|")
        package_fields[3], package_fields[5] = " Not started ", " Not recorded "
        self.rejected(text.replace(package, "|".join(package_fields)), "R9 overall status")

    def test_dated_first_package_acceptance_does_not_complete_extension(self):
        row = next(line for line in self.current_roadmap.splitlines() if line.startswith("| R9.1 |"))
        fields = row.split("|")
        fields[3] = " Completed "
        fields[5] = " [2026-10-06 scoped acceptance](#record) "
        self.assertEqual(validate_policy(self.readme,
                                        self.current_roadmap.replace(row, "|".join(fields))), [])

    def test_r9_invalid_status_and_parallel_active_packages_are_rejected(self):
        row = next(line for line in self.current_roadmap.splitlines() if line.startswith("| R9.1 |"))
        fields = row.split("|")
        fields[3] = " Almost done "
        self.rejected(self.current_roadmap.replace(row, "|".join(fields)), "invalid package status")
        # Both-active scenario is invalid independently of prerequisite failures.
        first_fields = row.split("|")
        first_fields[3] = " In progress "
        first = self.current_roadmap.replace(row, "|".join(first_fields))
        second = next(line for line in first.splitlines() if line.startswith("| R9.2 |"))
        second_fields = second.split("|")
        second_fields[3], second_fields[5] = " In progress ", " [Execution](#record) "
        self.rejected(first.replace(second, "|".join(second_fields)), "at most one active")


class CurrentRoadmapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.live_roadmap = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
        # Mutation scenarios stay stable as real packages progress; test the live
        # document independently rather than requiring it to remain unstarted.
        cls.roadmap = cls.live_roadmap
        for row in re.findall(r"^\| WPS-\d+ \|.*$", cls.roadmap, re.M):
            fields = row.split("|")
            fields[3], fields[5] = " Not started ", " Not recorded "
            cls.roadmap = cls.roadmap.replace(row, "|".join(fields))
        for key, value in {
            "Completed WPS packages": "0 of 7",
            "Active WPS package": "None",
            "Next WPS package": "WPS-0",
            "Execution authority": "Awaiting an owner instruction to execute WPS",
        }.items():
            cls.roadmap = re.sub(rf"^\| {re.escape(key)} \|.*$", f"| {key} | {value} |", cls.roadmap, flags=re.M)

    def change_row(self, text, package, status, evidence="Not recorded"):
        row = next(line for line in text.splitlines() if line.startswith(f"| {package} |"))
        fields = row.split("|")
        fields[3], fields[5] = f" {status} ", f" {evidence} "
        return text.replace(row, "|".join(fields))

    def rejected(self, text, expected):
        self.assertNotEqual(text, self.roadmap)
        errors = validate_current_roadmap(text)
        self.assertTrue(any(expected in error for error in errors), errors)

    def authorized(self):
        return self.roadmap.replace("Awaiting an owner instruction to execute WPS",
                                    "[Owner-authorized kickoff](#execution-record)")

    def test_current_ledger_passes(self):
        self.assertEqual(validate_current_roadmap(self.live_roadmap), [])
        self.assertEqual(validate_current_roadmap(self.roadmap), [])

    def test_missing_duplicate_and_invalid_rows(self):
        for text in (self.roadmap.replace("| WPS-6 |", "| WPS-5 |"),
                     self.roadmap.replace("| WPS-6 |", "| Removed |")):
            self.rejected(text, "exactly once")
        self.rejected(self.change_row(self.roadmap, "WPS-0", "Almost done"), "invalid status")

    def test_count_active_next_and_duplicate_summary(self):
        for before, after, expected in (
            ("| Completed WPS packages | 0 of 7 |", "| Completed WPS packages | 1 of 7 |", "completed count"),
            ("| Active WPS package | None |", "| Active WPS package | WPS-0 |", "Active WPS"),
            ("| Next WPS package | WPS-0 |", "| Next WPS package | WPS-6 |", "Next WPS"),
            ("| Completed WPS packages | 0 of 7 |", "| Completed WPS packages | 0 of 7 |\n| Completed WPS packages | 0 of 7 |", "Duplicate"),
        ):
            self.rejected(self.roadmap.replace(before, after), expected)

    def test_execution_needs_authority_and_evidence(self):
        self.rejected(self.change_row(self.roadmap, "WPS-0", "In progress"), "execution/evidence link")
        self.rejected(self.change_row(self.roadmap, "WPS-0", "In progress", "[Record](#record)"),
                      "linked owner execution authority")

    def test_completed_evidence_requires_visible_valid_date(self):
        for evidence in ("[Record](#2026-10-09)", "[2026-02-30 acceptance](#record)", "2026-10-09 no link"):
            text = self.change_row(self.authorized(), "WPS-0", "Completed", evidence)
            self.assertTrue(validate_current_roadmap(text))
            expected = "execution/evidence link" if "no link" in evidence else "valid dated"
            self.rejected(text, expected)

    def test_out_of_order_and_parallel_work(self):
        text = self.change_row(self.authorized(), "WPS-1", "In progress", "[Record](#record)")
        self.rejected(text, "prerequisite packages")
        text = self.change_row(text, "WPS-0", "In progress", "[Record](#record)")
        self.rejected(text, "single active")

    def test_valid_partial_and_complete_ledgers(self):
        text = self.change_row(self.authorized(), "WPS-0", "In progress", "[Record](#record)")
        text = text.replace("| Active WPS package | None |", "| Active WPS package | WPS-0 |")
        text = text.replace("| Next WPS package | WPS-0 |", "| Next WPS package | WPS-1 |")
        self.assertEqual(validate_current_roadmap(text), [])
        text = self.authorized()
        for index in range(7):
            text = self.change_row(text, f"WPS-{index}", "Completed", "[2026-10-09 acceptance](#record)")
        text = text.replace("| Completed WPS packages | 0 of 7 |", "| Completed WPS packages | 7 of 7 |")
        text = text.replace("| Next WPS package | WPS-0 |", "| Next WPS package | None |")
        self.assertEqual(validate_current_roadmap(text), [])

    def test_blocked_and_reopened_states_remain_active(self):
        for state in ("Blocked", "Reopened"):
            text = self.change_row(self.authorized(), "WPS-0", state, "[Record](#record)")
            text = text.replace("| Active WPS package | None |", "| Active WPS package | WPS-0 |")
            text = text.replace("| Next WPS package | WPS-0 |", "| Next WPS package | WPS-1 |")
            self.assertEqual(validate_current_roadmap(text), [])

    def test_history_and_delivery_boundaries_preserved(self):
        self.rejected(self.roadmap.replace("docs/archive/ROADMAP-2026-10-09.md", "missing.md"), "preserved checkpoint")
        self.rejected(self.roadmap.replace("Completion does not authorize push/merge, publication, installation or deployment",
                                          "Completion authorizes delivery"), "authority boundary")


class R12RoadmapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.live = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
        cls.planned = cls.live
        # A stable planning baseline lets tests cover both future states and the
        # actual live ledger, without freezing that ledger at a particular step.
        for row in re.findall(r"^\| R12\.\d+ \|.*$", cls.planned, re.M):
            fields = row.split("|")
            fields[3], fields[5] = " Not started ", " Not recorded "
            cls.planned = cls.planned.replace(row, "|".join(fields))
        for key, value in {
            "Completed R12 packages": "0 of 6",
            "Active R12 package": "None",
            "Next R12 package": "R12.1",
            "R12 execution authority": "Planning/documentation only; implementation needs a subsequent owner instruction",
        }.items():
            cls.planned = cls.summary(cls.planned, key, value)

    @staticmethod
    def summary(text, key, value):
        return re.sub(rf"^\| {re.escape(key)} \|.*$", f"| {key} | {value} |", text, flags=re.M)

    @staticmethod
    def row(text, package, status, evidence="[Execution](docs/R12_EXECUTION.md#record)"):
        before = next(line for line in text.splitlines() if line.startswith(f"| {package} |"))
        fields = before.split("|")
        fields[3], fields[5] = f" {status} ", f" {evidence} "
        return text.replace(before, "|".join(fields))

    def authorized(self):
        return self.summary(self.planned, "R12 execution authority",
                            "[Owner-authorized R12 implementation](docs/R12_EXECUTION.md#authority)")

    def rejected(self, text, expected):
        errors = validate_current_roadmap(text)
        self.assertTrue(any(expected in error for error in errors), errors)

    def test_live_and_planned_ledgers_pass(self):
        self.assertEqual(validate_current_roadmap(self.live), [])
        self.assertEqual(validate_current_roadmap(self.planned), [])

    def test_missing_duplicate_unknown_reordered_and_malformed_rows(self):
        first = next(line for line in self.planned.splitlines() if line.startswith("| R12.1 |"))
        second = next(line for line in self.planned.splitlines() if line.startswith("| R12.2 |"))
        for text in (
            self.planned.replace("| R12.6 |", "| Removed |"),
            self.planned.replace("| R12.6 |", "| R12.5 |"),
            self.planned.replace("| R12.6 |", "| R12.7 |"),
            self.planned.replace(first + "\n" + second, second + "\n" + first),
        ):
            self.rejected(text, "R12 tracker must contain")
        self.rejected(self.planned.replace(first, first + " extra |"), "five columns")
        self.rejected(self.row(self.planned, "R12.1", "Almost done"), "invalid status")

    def test_counter_active_next_and_duplicate_summary(self):
        for key, value, expected in (
            ("Completed R12 packages", "6 of 6", "R12 completed count"),
            ("Active R12 package", "R12.1", "Active R12"),
            ("Next R12 package", "R12.6", "Next R12"),
        ):
            self.rejected(self.summary(self.planned, key, value), expected)
        self.rejected(self.planned.replace("| Completed R12 packages | 0 of 6 |",
                                          "| Completed R12 packages | 0 of 6 |\n| Completed R12 packages | 0 of 6 |"),
                      "Duplicate current-state field")

    def test_own_authority_is_required_and_planning_link_is_not_execution(self):
        started = self.row(self.planned, "R12.1", "In progress")
        self.rejected(started, "Started R12 work requires linked owner execution authority")
        for authority in ("Owner authorized execution", "Awaiting [owner decision](#authority)",
                          "Planning/documentation only; [plan](docs/R12_WORDPRESS_ADMIN_DESIGN.md)"):
            self.rejected(self.summary(started, "R12 execution authority", authority),
                          "Started R12 work requires linked owner execution authority")
        # Completed WPS/R11's generic authority link cannot substitute for R12's.
        self.rejected(re.sub(r"^\| R12 execution authority \|.*\n", "", started, flags=re.M),
                      "R12 execution authority must be recorded")

    def test_started_requires_evidence_and_declared_prerequisite(self):
        self.rejected(self.row(self.authorized(), "R12.1", "In progress", "Not recorded"),
                      "R12.1: started package needs an execution/evidence link")
        self.rejected(self.planned.replace("Owner instruction to implement R12", "Inherited R11 authority"),
                      "R12.1: missing execution prerequisite")
        self.rejected(self.planned.replace("| Accepted R12.2 |", "| Accepted R12.1 |"),
                      "R12.3: missing execution prerequisite")

    def test_completion_requires_visible_valid_dated_evidence(self):
        for evidence, expected in (
            ("[Acceptance](#2026-11-01)", "valid dated acceptance"),
            ("[2026-02-30 acceptance](#record)", "valid dated acceptance"),
            ("2026-11-01 no link", "execution/evidence link"),
        ):
            self.rejected(self.row(self.authorized(), "R12.1", "Completed", evidence), expected)

    def test_out_of_order_including_premature_last_completion(self):
        for state in ("In progress", "Completed", "Blocked", "Reopened"):
            self.rejected(self.row(self.authorized(), "R12.6", state,
                                   "[2026-11-01 acceptance](docs/R12_EXECUTION.md#r126)"),
                          "R12.6: prerequisite packages must be Completed")

    def test_multiple_active_packages_are_rejected(self):
        text = self.row(self.authorized(), "R12.1", "In progress")
        text = self.row(text, "R12.2", "In progress")
        self.rejected(text, "Active R12 package must match the single active tracker row")

    def test_each_ordered_partial_and_complete_ledger_passes(self):
        text = self.authorized()
        for index in range(1, 7):
            started = self.row(text, f"R12.{index}", "In progress")
            started = self.summary(started, "Active R12 package", f"R12.{index}")
            started = self.summary(started, "Next R12 package", f"R12.{index + 1}" if index < 6 else "None")
            self.assertEqual(validate_current_roadmap(started), [])
            text = self.row(text, f"R12.{index}", "Completed",
                            f"[2026-11-01 acceptance](docs/R12_EXECUTION.md#r12{index})")
            text = self.summary(text, "Completed R12 packages", f"{index} of 6")
            text = self.summary(text, "Next R12 package", f"R12.{index + 1}" if index < 6 else "None")
            self.assertEqual(validate_current_roadmap(text), [])

    def test_blocked_and_reopened_are_active_and_not_completed(self):
        for state in ("Blocked", "Reopened"):
            text = self.row(self.authorized(), "R12.1", state)
            text = self.summary(text, "Active R12 package", "R12.1")
            text = self.summary(text, "Next R12 package", "R12.2")
            self.assertEqual(validate_current_roadmap(text), [])
            self.rejected(self.summary(text, "Completed R12 packages", "1 of 6"), "R12 completed count")


class R13RoadmapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.live = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
        cls.planned = cls.live
        # A stable planning baseline lets tests cover both future states and the
        # actual live ledger, without freezing that ledger at a particular step.
        for row in re.findall(r"^\| R13\.\d+ \|.*$", cls.planned, re.M):
            fields = row.split("|")
            fields[3], fields[5] = " Not started ", " Not recorded "
            cls.planned = cls.planned.replace(row, "|".join(fields))
        for key, value in {
            "Completed R13 packages": "0 of 4",
            "Active R13 package": "None",
            "Next R13 package": "R13.1",
            "R13 execution authority": "Planning/documentation only; implementation needs a subsequent owner instruction",
        }.items():
            cls.planned = cls.summary(cls.planned, key, value)

    @staticmethod
    def summary(text, key, value):
        return re.sub(rf"^\| {re.escape(key)} \|.*$", f"| {key} | {value} |", text, flags=re.M)

    @staticmethod
    def row(text, package, status, evidence="[Execution](docs/R13_EXECUTION.md#record)"):
        before = next(line for line in text.splitlines() if line.startswith(f"| {package} |"))
        fields = before.split("|")
        fields[3], fields[5] = f" {status} ", f" {evidence} "
        return text.replace(before, "|".join(fields))

    def authorized(self):
        return self.summary(self.planned, "R13 execution authority",
                            "[Owner-authorized R13 implementation](docs/R13_EXECUTION.md#authority)")

    def rejected(self, text, expected):
        errors = validate_current_roadmap(text)
        self.assertTrue(any(expected in error for error in errors), errors)

    def test_live_and_planned_ledgers_pass(self):
        self.assertEqual(validate_current_roadmap(self.live), [])
        self.assertEqual(validate_current_roadmap(self.planned), [])

    def test_missing_duplicate_unknown_reordered_and_malformed_rows(self):
        first = next(line for line in self.planned.splitlines() if line.startswith("| R13.1 |"))
        second = next(line for line in self.planned.splitlines() if line.startswith("| R13.2 |"))
        for text in (
            self.planned.replace("| R13.4 |", "| Removed |"),
            self.planned.replace("| R13.4 |", "| R13.3 |"),
            self.planned.replace("| R13.4 |", "| R13.5 |"),
            self.planned.replace(first + "\n" + second, second + "\n" + first),
        ):
            self.rejected(text, "R13 tracker must contain")
        self.rejected(self.planned.replace(first, first + " extra |"), "five columns")
        self.rejected(self.row(self.planned, "R13.1", "Almost done"), "invalid status")

    def test_counter_active_next_and_duplicate_summary(self):
        for key, value, expected in (
            ("Completed R13 packages", "6 of 4", "R13 completed count"),
            ("Active R13 package", "R13.1", "Active R13"),
            ("Next R13 package", "R13.4", "Next R13"),
        ):
            self.rejected(self.summary(self.planned, key, value), expected)
        self.rejected(self.planned.replace("| Completed R13 packages | 0 of 4 |",
                                          "| Completed R13 packages | 0 of 4 |\n| Completed R13 packages | 0 of 4 |"),
                      "Duplicate current-state field")

    def test_own_authority_is_required_and_planning_link_is_not_execution(self):
        started = self.row(self.planned, "R13.1", "In progress")
        self.rejected(started, "Started R13 work requires linked owner execution authority")
        for authority in ("Owner authorized execution", "Awaiting [owner decision](#authority)",
                          "Planning/documentation only; [plan](docs/R13_AUDIT_REMEDIATION.md)"):
            self.rejected(self.summary(started, "R13 execution authority", authority),
                          "Started R13 work requires linked owner execution authority")
        # Completed WPS/R11's generic authority link cannot substitute for R13's.
        self.rejected(re.sub(r"^\| R13 execution authority \|.*\n", "", started, flags=re.M),
                      "R13 execution authority must be recorded")

    def test_started_requires_evidence_and_declared_prerequisite(self):
        self.rejected(self.row(self.authorized(), "R13.1", "In progress", "Not recorded"),
                      "R13.1: started package needs an execution/evidence link")
        self.rejected(self.planned.replace("Owner instruction to implement R13.1", "Inherited R11 authority"),
                      "R13.1: missing execution prerequisite")
        self.rejected(self.planned.replace("| Accepted R13.2 |", "| Accepted R13.1 |"),
                      "R13.3: missing execution prerequisite")

    def test_completion_requires_visible_valid_dated_evidence(self):
        for evidence, expected in (
            ("[Acceptance](#2026-11-01)", "valid dated acceptance"),
            ("[2026-02-30 acceptance](#record)", "valid dated acceptance"),
            ("2026-11-01 no link", "execution/evidence link"),
        ):
            self.rejected(self.row(self.authorized(), "R13.1", "Completed", evidence), expected)

    def test_out_of_order_including_premature_last_completion(self):
        for state in ("In progress", "Completed", "Blocked", "Reopened"):
            self.rejected(self.row(self.authorized(), "R13.4", state,
                                   "[2026-11-01 acceptance](docs/R13_EXECUTION.md#r136)"),
                          "R13.4: prerequisite packages must be Completed")

    def test_multiple_active_packages_are_rejected(self):
        text = self.row(self.authorized(), "R13.1", "In progress")
        text = self.row(text, "R13.2", "In progress")
        self.rejected(text, "Active R13 package must match the single active tracker row")

    def test_each_ordered_partial_and_complete_ledger_passes(self):
        text = self.authorized()
        for index in range(1, 5):
            started = self.row(text, f"R13.{index}", "In progress")
            started = self.summary(started, "Active R13 package", f"R13.{index}")
            started = self.summary(started, "Next R13 package", f"R13.{index + 1}" if index < 4 else "None")
            self.assertEqual(validate_current_roadmap(started), [])
            text = self.row(text, f"R13.{index}", "Completed",
                            f"[2026-11-01 acceptance](docs/R13_EXECUTION.md#r13{index})")
            text = self.summary(text, "Completed R13 packages", f"{index} of 4")
            text = self.summary(text, "Next R13 package", f"R13.{index + 1}" if index < 4 else "None")
            self.assertEqual(validate_current_roadmap(text), [])

    def test_blocked_and_reopened_are_active_and_not_completed(self):
        for state in ("Blocked", "Reopened"):
            text = self.row(self.authorized(), "R13.1", state)
            text = self.summary(text, "Active R13 package", "R13.1")
            text = self.summary(text, "Next R13 package", "R13.2")
            self.assertEqual(validate_current_roadmap(text), [])
            self.rejected(self.summary(text, "Completed R13 packages", "1 of 4"), "R13 completed count")


class R14RoadmapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.live = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
        cls.planned = cls.live
        for index in range(1, 4):
            cls.planned = cls.row(cls.planned, f"R14.{index}", "Not started", "Not recorded")
        for key, value in {"Completed R14 packages": "0 of 3", "Active R14 package": "None",
                           "Next R14 package": "R14.1", "R14 execution authority":
                           "Planning/documentation only; [plan](docs/R14_AUDIT_REMEDIATION.md)"}.items():
            cls.planned = cls.summary(cls.planned, key, value)

    summary = staticmethod(R13RoadmapTests.summary)

    @staticmethod
    def row(text, package, status, evidence="[Execution](docs/R14_EXECUTION.md)"):
        return R13RoadmapTests.row(text, package, status, evidence)

    def test_live_planning_and_all_ordered_states(self):
        self.assertEqual(validate_current_roadmap(self.live), [])
        self.assertEqual(validate_current_roadmap(self.planned), [])
        text = self.summary(self.planned, "R14 execution authority", "[Owner execution](docs/R14_EXECUTION.md#authority)")
        for index in range(1, 4):
            for state in ("In progress", "Blocked", "Reopened"):
                current = self.row(text, f"R14.{index}", state)
                current = self.summary(current, "Active R14 package", f"R14.{index}")
                current = self.summary(current, "Next R14 package", f"R14.{index + 1}" if index < 3 else "None")
                self.assertEqual(validate_current_roadmap(current), [])
            text = self.row(text, f"R14.{index}", "Completed", "[2026-11-02 acceptance](docs/R14_EXECUTION.md)")
            text = self.summary(text, "Completed R14 packages", f"{index} of 3")
            text = self.summary(text, "Next R14 package", f"R14.{index + 1}" if index < 3 else "None")
            self.assertEqual(validate_current_roadmap(text), [])

    def test_invalid_inventory_and_summary(self):
        row = next(line for line in self.planned.splitlines() if line.startswith("| R14.1 |"))
        for text in (self.planned.replace(row, ""), self.planned.replace(row, row + "\n" + row),
                     self.planned.replace("| R14.3 |", "| R14.4 |"),
                     self.row(self.planned, "R14.1", "Almost done")):
            self.assertTrue(validate_current_roadmap(text))
        for key, value in (("Completed R14 packages", "1 of 3"), ("Active R14 package", "R14.1"),
                           ("Next R14 package", "R14.3")):
            self.assertTrue(validate_current_roadmap(self.summary(self.planned, key, value)))

    def test_no_inherited_authority_or_premature_acceptance(self):
        started = self.row(self.planned, "R14.1", "In progress")
        self.assertIn("Started R14 work requires linked owner execution authority", validate_current_roadmap(started))
        authorized = self.summary(self.planned, "R14 execution authority", "[Owner execution](docs/R14_EXECUTION.md#authority)")
        for state in ("In progress", "Completed", "Blocked", "Reopened"):
            errors = validate_current_roadmap(self.row(authorized, "R14.3", state,
                                                     "[2026-11-02 acceptance](docs/R14_EXECUTION.md)"))
            self.assertIn("R14.3: prerequisite packages must be Completed", errors)
        for evidence in ("Not recorded", "[Undated](docs/R14_EXECUTION.md)", "[2026-02-30](#record)"):
            self.assertTrue(validate_current_roadmap(self.row(authorized, "R14.1", "Completed", evidence)))
        self.assertTrue(validate_current_roadmap(self.row(started, "R14.2", "In progress")))


class R15RoadmapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.live = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
        cls.planned = cls.live
        for index in range(1, 4):
            cls.planned = cls.row(cls.planned, f"R15.{index}", "Not started", "Not recorded")
        for key, value in {"Completed R15 packages": "0 of 3", "Active R15 package": "None",
                           "Next R15 package": "R15.1", "R15 execution authority":
                           "Planning/documentation only; [plan](docs/R15_AUDIT_REMEDIATION.md)"}.items():
            cls.planned = cls.summary(cls.planned, key, value)

    summary = staticmethod(R13RoadmapTests.summary)

    @staticmethod
    def row(text, package, status, evidence="[Execution](docs/R15_EXECUTION.md)"):
        return R13RoadmapTests.row(text, package, status, evidence)

    def test_live_planning_and_all_ordered_states(self):
        self.assertEqual(validate_current_roadmap(self.live), [])
        self.assertEqual(validate_current_roadmap(self.planned), [])
        text = self.summary(self.planned, "R15 execution authority", "[Owner execution](docs/R15_EXECUTION.md#authority)")
        for index in range(1, 4):
            for state in ("In progress", "Blocked", "Reopened"):
                current = self.row(text, f"R15.{index}", state)
                current = self.summary(current, "Active R15 package", f"R15.{index}")
                current = self.summary(current, "Next R15 package", f"R15.{index + 1}" if index < 3 else "None")
                self.assertEqual(validate_current_roadmap(current), [])
            text = self.row(text, f"R15.{index}", "Completed", "[2026-11-02 acceptance](docs/R15_EXECUTION.md)")
            text = self.summary(text, "Completed R15 packages", f"{index} of 3")
            text = self.summary(text, "Next R15 package", f"R15.{index + 1}" if index < 3 else "None")
            self.assertEqual(validate_current_roadmap(text), [])

    def test_invalid_inventory_and_summary(self):
        row = next(line for line in self.planned.splitlines() if line.startswith("| R15.1 |"))
        for text in (self.planned.replace(row, ""), self.planned.replace(row, row + "\n" + row),
                     self.planned.replace("| R15.3 |", "| R15.4 |"),
                     self.row(self.planned, "R15.1", "Almost done")):
            self.assertTrue(validate_current_roadmap(text))
        for key, value in (("Completed R15 packages", "1 of 3"), ("Active R15 package", "R15.1"),
                           ("Next R15 package", "R15.3")):
            self.assertTrue(validate_current_roadmap(self.summary(self.planned, key, value)))

    def test_no_inherited_authority_or_premature_acceptance(self):
        started = self.row(self.planned, "R15.1", "In progress")
        self.assertIn("Started R15 work requires linked owner execution authority", validate_current_roadmap(started))
        authorized = self.summary(self.planned, "R15 execution authority", "[Owner execution](docs/R15_EXECUTION.md#authority)")
        for state in ("In progress", "Completed", "Blocked", "Reopened"):
            errors = validate_current_roadmap(self.row(authorized, "R15.3", state,
                                                     "[2026-11-02 acceptance](docs/R15_EXECUTION.md)"))
            self.assertIn("R15.3: prerequisite packages must be Completed", errors)
        for evidence in ("Not recorded", "[Undated](docs/R15_EXECUTION.md)", "[2026-02-30](#record)"):
            self.assertTrue(validate_current_roadmap(self.row(authorized, "R15.1", "Completed", evidence)))
        self.assertTrue(validate_current_roadmap(self.row(started, "R15.2", "In progress")))

    def test_r14_authority_cannot_start_r15(self):
        text = self.row(self.planned, "R15.1", "In progress")
        text = self.summary(text, "R15 execution authority", "[Owner execution](docs/R14_EXECUTION.md#authority)")
        self.assertIn("Started R15 work requires linked owner execution authority", validate_current_roadmap(text))


class R16RoadmapTests(unittest.TestCase):
    def test_completed_scope_order_and_authority(self):
        live = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
        self.assertEqual(validate_current_roadmap(live), [])
        for altered in (
            live.replace("Completed R16 packages | 7 of 7", "Completed R16 packages | 6 of 7"),
            live.replace("docs/R16_EXECUTION.md#authority", "docs/R15_EXECUTION.md#authority"),
            live.replace("Accepted R16.6", "Accepted R16.5"),
            R13RoadmapTests.row(live, "R16.3", "Reopened"),
            R13RoadmapTests.row(live, "R16.7", "Completed", "Not recorded"),
        ):
            self.assertTrue(validate_current_roadmap(altered))


class R17RoadmapTests(unittest.TestCase):
    def test_order_authority_counts_and_dates(self):
        live = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
        self.assertEqual(validate_current_roadmap(live), [])
        row = R13RoadmapTests.row
        for altered, reason in (
            (live.replace("Accepted R17.1", "Accepted R16.7"), "missing execution prerequisite"),
            (row(row(live, "R17.1", "Reopened"), "R17.2", "In progress"), "prerequisite packages"),
            (live.replace("docs/R17_EXECUTION.md#authority", "docs/R16_EXECUTION.md#authority"), "owner execution authority"),
            (live.replace("Completed R17 packages", "Completed R17? packages"), "completed count"),
            (row(live, "R17.1", "Completed", "[2026-02-31](x)"), "dated acceptance"),
            (row(live, "R17.1", "Completed", "2026-12-20"), "evidence link"),
        ):
            self.assertTrue(any(reason in issue for issue in validate_current_roadmap(altered)), reason)


class R18RoadmapTests(unittest.TestCase):
    def test_completed_scope_and_authority(self):
        live = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
        self.assertEqual(validate_current_roadmap(live), [])
        for altered in (
            live.replace("Completed R18 packages | 6 of 6", "Completed R18 packages | 5 of 6"),
            live.replace("docs/R18_EXECUTION.md#authority", "docs/R17_EXECUTION.md#authority"),
            live.replace("Accepted R18.5", "Accepted R18.4"),
            R13RoadmapTests.row(live, "R18.2", "Reopened"),
            R13RoadmapTests.row(live, "R18.6", "Completed", "Not recorded"),
        ):
            self.assertTrue(validate_current_roadmap(altered))


if __name__ == "__main__":
    unittest.main()
