"""Surge-only offline rule and example checks; these do not run Surge itself."""

import importlib.util
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("validate_rules", ROOT / "tools/validate_rules.py")
rules = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = rules
SPEC.loader.exec_module(rules)


class SurgeRules(unittest.TestCase):
    def process_match(self, expression, process, platform="macos"):
        return rules.matches(rules.Rule("PROCESS-NAME", expression),
                             {"client": "Surge", "platform": platform, "process": process})

    def test_filename_mode_matches_basename_and_documented_wildcards(self):
        self.assertTrue(self.process_match("parsecd", "/Applications/Parsec.app/Contents/MacOS/parsecd"))
        self.assertTrue(self.process_match("Telegram*", "/Applications/Telegram.app/Contents/MacOS/Telegram Helper"))
        self.assertTrue(self.process_match("app?", "/opt/apps/app1"))
        self.assertFalse(self.process_match("app?", "/opt/apps/app12"))
        self.assertFalse(self.process_match("Telegram", "/Applications/Other.app/Contents/MacOS/telegram"))
        self.assertFalse(self.process_match("app[12]", "/opt/apps/app1"))
        self.assertTrue(self.process_match("app[12]", "/opt/apps/app[12]"))

    def test_full_path_mode_is_case_sensitive(self):
        pattern = "/Applications/Telegram.app/Contents/MacOS/*"
        self.assertTrue(self.process_match(pattern, "/Applications/Telegram.app/Contents/MacOS/Telegram Helper"))
        self.assertFalse(self.process_match(pattern, "/Users/test/Applications/Telegram.app/Contents/MacOS/Telegram"))
        self.assertFalse(self.process_match(pattern, "/applications/Telegram.app/Contents/MacOS/Telegram"))
        self.assertFalse(self.process_match(pattern, "Telegram"))

    def test_bundle_prefix_keeps_directory_boundary(self):
        bundle = "/Applications/ChatGPT.app/"
        self.assertTrue(self.process_match(bundle, "/Applications/ChatGPT.app/Contents/MacOS/ChatGPT"))
        self.assertTrue(self.process_match(bundle, "/Applications/ChatGPT.app/Contents/Frameworks/Helper.app/Contents/MacOS/Helper"))
        for path in ("/Applications/ChatGPT.app.backup/Contents/MacOS/Helper",
                     "/Applications/Other.app/Contents/MacOS/ChatGPT",
                     "/applications/ChatGPT.app/Contents/MacOS/ChatGPT", "ChatGPT", ""):
            with self.subTest(path=path):
                self.assertFalse(self.process_match(bundle, path))

    def test_process_rules_do_not_match_ios_or_unattributed_requests(self):
        for pattern in ("Telegram", "/Applications/Telegram.app/", "/Applications/*/Contents/MacOS/Telegram"):
            with self.subTest(pattern=pattern):
                self.assertFalse(self.process_match(pattern, "/Applications/Telegram.app/Contents/MacOS/Telegram", "ios"))
                self.assertFalse(self.process_match(pattern, "", "macos"))
                self.assertFalse(self.process_match(pattern, "Telegram", "tvos"))

    def test_other_clients_keep_their_existing_process_semantics(self):
        rule = rules.Rule("PROCESS-NAME", "Parsecd")
        self.assertTrue(rules.matches(rule, {"client": "Loon", "platform": "macos", "process": "parsecd"}))
        self.assertFalse(rules.matches(rule, {"client": "Loon", "platform": "macos", "process": "/opt/Parsecd"}))
        self.assertTrue(rules.matches(rule, {"client": "Clash", "process": "Parsecd"}))
        self.assertFalse(rules.matches(rule, {"client": "Clash", "process": "/opt/Parsecd"}))

    def test_unknown_fixture_targets_fail_instead_of_skipping(self):
        parsed = {("Surge", "AppleTransfer"): [rules.Rule("DOMAIN", "example.com")]}
        cases = [
            {"name": "misspelled client", "group": "AppleTransfer", "clients": ["Surgee"], "sample": {}, "match": False},
            {"name": "misspelled group", "group": "AppleTransfers", "clients": ["Surge"], "sample": {}, "match": False},
            {"name": "unpublished other client", "group": "AppleTransfer", "clients": ["Loon"], "sample": {}, "match": False},
            {"name": "retired platform category", "group": "macos/AI", "clients": ["Surge"], "sample": {}, "match": False},
        ]
        assertions, problems = rules.check_fixtures(cases, parsed)
        self.assertEqual(assertions, 0)
        self.assertEqual(len(problems), 4)
        self.assertTrue(any("unknown fixture client Surgee" in problem for problem in problems))
        self.assertTrue(any("Surge/AppleTransfers" in problem for problem in problems))
        self.assertTrue(any("Loon/AppleTransfer" in problem for problem in problems))
        self.assertTrue(any("retired Surge platform fixture group macos/AI" in problem for problem in problems))

    def test_apple_transfer_keeps_exact_facetime_subrules(self):
        transfer = rules.read_rules(ROOT / "Surge/rule/AppleTransfer.list", "Surge")
        facetime = rules.read_rules(ROOT / "Surge/rule/FaceTime.list", "Surge")
        self.assertTrue(set(facetime).issubset(set(transfer)))
        self.assertEqual([rule for rule in transfer if rule.kind == "AND"],
                         [rule for rule in facetime if rule.kind == "AND"])
        self.assertTrue(all(child.flags == ("no-resolve",)
                            for rule in transfer for child in rule.children if child.kind in rules.IP_TYPES))
        self.assertFalse(any(rule.kind in rules.IP_TYPES for rule in transfer))

    def test_shared_lists_append_only_the_reviewed_process_conditions(self):
        self.assertFalse((ROOT / "Surge/rule/macos").exists())
        for group, additions in rules.SURGE_PROCESS_ADDITIONS.items():
            parsed = rules.read_rules(ROOT / "Surge/rule" / (group + ".list"), "Surge")
            original = rules.read_rules(ROOT / "Loon/rule" / (group + ".lsr"), "Loon")
            with self.subTest(group=group):
                self.assertEqual(parsed[:-2], original)
                self.assertEqual(parsed[-2:], [rules.Rule("PROCESS-NAME", value) for value in additions])

    def test_shared_rule_audit_still_rejects_other_matcher_changes(self):
        original_read = rules.read_rules
        target = ROOT / "Surge/rule/AI.list"
        for mutation in (lambda values: values + [rules.Rule("PROCESS-NAME", "*")],
                         lambda values: values[1:],
                         lambda values: values[:-1]):
            def changed_read(path, client):
                values = original_read(path, client)
                return mutation(values) if path == target else values
            with self.subTest(mutation=mutation), patch.object(rules, "read_rules", side_effect=changed_read):
                report = rules.audit()
                self.assertTrue(any(problem.startswith("Surge/AI: match objects differ") for problem in report["problems"]))

    def test_common_domains_match_on_both_platforms_while_processes_remain_mac_only(self):
        examples = {
            "AI": ("api.openai.com", "ChatGPT"),
            "Telegram": ("api.telegram.org", "Telegram"),
            "Spotify": ("api.spotify.com", "Spotify"),
            "WeChat": ("weixin.qq.com", "WeChat"),
            "Steam": ("store.steampowered.com", "steam_osx"),
        }
        for group, (host, process) in examples.items():
            parsed = rules.read_rules(ROOT / "Surge/rule" / (group + ".list"), "Surge")
            with self.subTest(group=group):
                for platform in ("ios", "macos"):
                    self.assertTrue(any(rules.matches(rule, {"client": "Surge", "platform": platform, "host": host}) for rule in parsed))
                self.assertTrue(any(rules.matches(rule, {"client": "Surge", "platform": "macos", "process": process}) for rule in parsed))
                self.assertFalse(any(rules.matches(rule, {"client": "Surge", "platform": "ios", "process": process}) for rule in parsed))

    def test_steam_contains_only_reviewed_domains_and_two_process_rules(self):
        parsed = rules.read_rules(ROOT / "Surge/rule/Steam.list", "Surge")
        domains = ("steampowered.com", "steamcommunity.com", "steamgames.com",
                   "steamusercontent.com", "steamcontent.com", "steamstatic.com")
        expected = [rules.Rule("DOMAIN-SUFFIX", domain) for domain in domains]
        expected.extend([rules.Rule("PROCESS-NAME", "/Applications/Steam.app/"),
                         rules.Rule("PROCESS-NAME", "steam_osx")])
        self.assertEqual(parsed, expected)


class SurgeExampleOrder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (ROOT / "Surge/Profiles/Rules-iOS-macOS.dconf").read_text()
        prefix = "https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Surge/rule/"
        cls.order = []
        for line in cls.text.splitlines():
            if not line.startswith("RULE-SET,"):
                continue
            fields = line.split(",")
            if fields[1].startswith(prefix):
                cls.order.append(fields[1][len(prefix):].removesuffix(".list"))
        cls.parsed = {group: rules.read_rules(ROOT / "Surge/rule" / (group + ".list"), "Surge")
                      for group in cls.order}

    def first_group(self, sample):
        sample = {"client": "Surge", "platform": "ios", **sample}
        return next((group for group in self.order if any(rules.matches(rule, sample) for rule in self.parsed[group])), None)

    def first_domain_group(self, host):
        return self.first_group({"host": host})

    def test_priority_is_encoded_in_actual_reference_order(self):
        self.assertIn("[Rule]", self.text)
        self.assertEqual(len(self.order), 29)
        self.assertEqual(len(set(self.order)), len(self.order))
        self.assertIn("AppleTransfer", self.order)
        self.assertIn("Steam", self.order)
        self.assertNotIn("FaceTime", self.order)
        for before, after in (("SiriAI", "AI"), ("AI", "Google"), ("AI", "Apple"),
                              ("AI", "Microsoft"), ("AppleTransfer", "Apple"),
                              ("ParsecP2P", "Parsec"), ("GitHub", "Microsoft")):
            with self.subTest(before=before, after=after):
                self.assertLess(self.order.index(before), self.order.index(after))
        self.assertNotIn("/rule/macos/", self.text)
        self.assertNotIn("#!MACOS-ONLY", self.text)
        self.assertNotIn("#!IOS-ONLY", self.text)
        self.assertRegex(self.text, r"(?m)^RULE-SET,[^\n]+/Steam\.list,Game(?:,|$)")

    def test_process_conditions_take_effect_at_their_service_reference(self):
        sample = {"host": "github.com", "process": "/Applications/ChatGPT.app/Contents/MacOS/ChatGPT"}
        self.assertEqual(self.first_group({**sample, "platform": "macos"}), "AI")
        self.assertEqual(self.first_group({**sample, "platform": "ios"}), "GitHub")
        # An earlier specific rule keeps priority even when the app is known.
        self.assertEqual(self.first_group({**sample, "host": "localhost", "platform": "macos"}), "LAN")
        self.assertEqual(self.first_group({"host": "api.openai.com", "process": "Telegram", "platform": "macos"}), "AI")

    def test_reviewed_domain_intersections_keep_expected_first_policy(self):
        catalog = json.loads((ROOT / "tools/reviewed-domain-overlaps.json").read_text())
        for entry in catalog["intersections"]:
            expected = "AppleTransfer" if entry["expected_group"] == "FaceTime" else entry["expected_group"]
            for host in entry["hosts"]:
                with self.subTest(host=host):
                    self.assertEqual(self.first_domain_group(host), expected)

    def test_transfer_and_specialized_endpoints_precede_general_apple(self):
        for host, expected in {
            "p123-content.icloud-content.com": "AppleTransfer",
            "iosapps.itunes.apple.com": "AppleTransfer",
            "osxapps.itunes.apple.com": "AppleTransfer",
            "iosapps.itunes.g.aaplimg.com": "AppleTransfer",
            "osxapps.itunes.g.aaplimg.com": "AppleTransfer",
            "facetime.apple.com": "AppleTransfer",
            "apple-relay.apple.com": "SiriAI",
            "www.icloud.com": "Apple",
            "setup.icloud.com": "Apple",
            "stun.parsec.app": "ParsecP2P",
            "productionresultssa0.blob.core.windows.net": "GitHub",
            "aistudio.google.com": "AI",
            "icloud-content.com.attacker.invalid": None,
        }.items():
            with self.subTest(host=host):
                self.assertEqual(self.first_domain_group(host), expected)


if __name__ == "__main__":
    unittest.main()
