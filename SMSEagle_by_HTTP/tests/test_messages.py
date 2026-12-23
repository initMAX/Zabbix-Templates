"""Offline regression tests for the shipped YAML. Requires PyYAML and Node.js."""
import json
from urllib.parse import unquote
from pathlib import Path
import subprocess
import unittest

import yaml


TEMPLATE = Path(__file__).resolve().parents[1] / "7.0/template_smseagle_http_7.0.yaml"
EXPORT = yaml.safe_load(TEMPLATE.read_text(encoding="utf-8"))["zabbix_export"]
T = EXPORT["templates"][0]
ITEMS = {item["key"]: item for item in T["items"]}
MODEMS = next(d for d in T["discovery_rules"] if d["key"] == "modem.discovery")
PROTOTYPES = {item["key"]: item for item in MODEMS["item_prototypes"]}
QUEUE = ITEMS["messages.outbox.overdue"]
CARRIER = PROTOTYPES["modem.carrier.warning[{#MODEM.NUMBER}]"]
MACROS = {m["macro"]: m.get("value", "") for m in T["macros"]}
MASTER = PROTOTYPES["modem.messages.full_info[{#MODEM.NUMBER}]"]

# Execute the actual Zabbix scripts against a fixed clock and a fake HTTP client.
RUNNER = r"""
const input = JSON.parse(require("fs").readFileSync(0, "utf8"));
const assert = require("node:assert/strict");
process.env.TZ = "Europe/Prague";
Date.now = () => Date.parse(input.time);
let urls = [], header;
class HttpRequest {
    addHeader(value) { header = value; }
    get(url) {
        assert.equal(header, "access-token: " + input.value.token);
        urls.push(url);
        return JSON.stringify(input.response);
    }
    getStatus() { return input.status; }
}
const run = new Function("value", "HttpRequest", input.script);
try {
    const value = typeof input.value === "string" ? input.value : JSON.stringify(input.value);
    const result = run(value, HttpRequest);
    console.log(JSON.stringify({result, urls}));
} catch (error) {
    console.log(JSON.stringify({error: String(error), urls}));
}
"""


def execute(script, value, response=None, status=200, time="2026-01-01T00:02:00Z"):
    payload = dict(script=script, value=value, response=response, status=status, time=time)
    result = subprocess.run(["node", "-e", RUNNER], input=json.dumps(payload),
                            check=True, text=True, capture_output=True)
    return json.loads(result.stdout)


def queue(response, age=None, offset="local", **options):
    params = {p["name"]: MACROS.get(p["value"], "") for p in QUEUE["parameters"]}
    params.update(url="https://gateway.example/", token="stub", offset=offset)
    if age is not None:
        params["age"] = age
    return execute(QUEUE["params"], params, response, **options)


class MessageTest(unittest.TestCase):
    def test_gateway_wall_time_and_rollover(self):
        for offset, date, expected in [
            ("local", "2026-01-01", "2026-01-01T00%3A57%3A00"),
            ("local", "2026-07-01", "2026-07-01T01%3A57%3A00"),
            ("-03:30", "2026-01-01", "2025-12-31T20%3A27%3A00"),
            ("+05:45", "2026-01-01", "2026-01-01T05%3A42%3A00"),
        ]:
            with self.subTest(offset=offset, date=date):
                output = queue({"outbox": 2}, offset=offset, time=date+"T00:02:00Z")
                url = "https://gateway.example/api/v2/messages/count/outbox?date_to=" + expected
                self.assertEqual(output, {"result": 2, "urls": [url]})

    def test_outbox_duration_and_legacy_overrides(self):
        macro = "{$SMSEAGLE.OUTBOX.AGE.MIN}"
        self.assertEqual(MACROS[macro], "5m")
        for age, expected in [
            ("60s", "2026-01-01T00:01:00"),
            ("90s", "2026-01-01T00:00:30"),
            ("5m", "2025-12-31T23:57:00"),
            ("65m", "2025-12-31T22:57:00"),
            ("65", "2025-12-31T22:57:00"),
            ("1h", "2025-12-31T23:02:00"),
            ("1d", "2025-12-31T00:02:00"),
            ("1w", "2025-12-25T00:02:00"),
            ("365d", "2025-01-01T00:02:00"),
        ]:
            with self.subTest(age=age):
                result = queue({"outbox": 0}, age=age, offset="+00:00")
                self.assertEqual(unquote(result["urls"][0]).split("date_to=")[1], expected)
        alarm = next(t for t in EXPORT["triggers"] if macro in t["name"])
        self.assertTrue(alarm["name"].endswith(macro))

    def test_reject_bad_configuration_before_request(self):
        for options in ({"age": "0"}, {"age": "0m"}, {"age": "-5"}, {"age": "59s"},
                        {"age": "366d"}, {"age": "5min"}, {"age": "1h5m"}, {"age": "1.5h"},
                        {"offset": "+01:60"}, {"offset": "-14:01"}, {"offset": "CET"}):
            with self.subTest(options=options):
                output = queue({"outbox": 0}, **options)
                self.assertIn("error", output)
                self.assertEqual(output["urls"], [])

    def test_missing_counts_cannot_clear_a_queue_alarm(self):
        for bad in (None, {}, {"outbox": -1}, {"outbox": False}, {"outbox": None},
                    {"outbox": ""}, {"outbox": [0]}, {"outbox": 0.5}):
            with self.subTest(bad=bad):
                self.assertIn("error", queue(bad))
        denied = queue({"outbox": 0, "message": "private text"}, status=403)
        self.assertIn("403", denied["error"])
        self.assertNotIn("private text", denied["error"])
        self.assertEqual(queue({"outbox": 0})["result"], 0)
        self.assertEqual(queue({"outbox": "3"})["result"], "3")

    def test_each_modem_uses_one_validated_response(self):
        self.assertTrue(MASTER["url"].endswith("/messages/count/?modem_no={#MODEM.NUMBER}"))
        self.assertEqual(MASTER["preprocessing"], ITEMS["messages.full_info"]["preprocessing"])
        script = MASTER["preprocessing"][0]["parameters"][0]
        counts = dict(inbox=1, outbox=2, error=3, sent=4, delivered=5)
        self.assertEqual(json.loads(execute(script, counts)["result"]), counts)
        for folder in counts:
            with self.subTest(folder=folder):
                key = "modem.messages." + folder + "[{#MODEM.NUMBER}]"
                child = PROTOTYPES[key]
                self.assertEqual(child["master_item"]["key"], MASTER["key"])
                self.assertEqual(child["preprocessing"][0]["parameters"], ["$."+folder])
                partial = counts.copy()
                del partial[folder]
                self.assertIn("error", execute(script, partial))
                self.assertIn("error", execute(script, dict(counts, **{folder: [0]})))

    def test_no_throttling_for_alarm_inputs(self):
        for item in [ITEMS["messages.error"], QUEUE,
                     PROTOTYPES["modem.messages.error[{#MODEM.NUMBER}]"]]:
            self.assertFalse(any(step["type"].startswith("DISCARD_UNCHANGED")
                                 for step in item.get("preprocessing", [])))


def sms(text, **overrides):
    data = dict(number="TestMobile", text=text, modem_no=2,
                receive_date="2026-01-01T01:00:00+01:00")
    return dict(data, **overrides)


def carrier(messages, status=200, **overrides):
    params = {p["name"]: MACROS.get(p["value"], "") for p in CARRIER["parameters"]}
    params.update(url="https://gateway.example", sender="TestMobile", modem="2",
                  token="stub", enabled="1")
    params.update(overrides)
    output = execute(CARRIER["params"], params, messages, status)
    if "result" in output:
        preprocessing = CARRIER["preprocessing"][0]["parameters"][0]
        output["result"] = execute(preprocessing, output["result"])["result"]
    return output


class CarrierTest(unittest.TestCase):
    def test_disabled_means_no_request(self):
        parameters = {param["name"]: param["value"] for param in CARRIER["parameters"]}
        self.assertEqual(parameters["token"], "{$TOKEN.API.SMSEAGLE}")
        self.assertEqual(MACROS["{$SMSEAGLE.CARRIER.ENABLED}"], "0")
        self.assertIn("{#MODEM.NUMBER}", parameters["enabled"])
        self.assertEqual(carrier([], enabled="0"), {"result": 0, "urls": []})
        self.assertEqual(MACROS["{$SMSEAGLE.CARRIER.SENDER}"], "")
        self.assertEqual(carrier([], sender="", enabled="0", token=""), {"result": 0, "urls": []})

    def test_rotating_senders_do_not_require_a_number(self):
        for sender in ("", "  "):
            for number in ("ExampleMobile", "+12345", "999"):
                output = carrier([sms("Insufficient credit", number=number)], sender=sender)
                self.assertEqual(output["result"], 3)
                self.assertNotIn("number=", output["urls"][0])
                self.assertIn("modem_no=2", output["urls"][0])
        self.assertEqual(carrier([sms("Low balance", modem_no=1)], sender="")["result"], 1)
        self.assertEqual(carrier([sms("Your balance is 10 EUR")], sender="")["result"], 1)
        self.assertEqual(carrier([sms("Low credit", number="Other")])["result"], 1)

    def test_only_sender_modem_and_time_window_requested(self):
        output = carrier([], sender="+12345")
        self.assertEqual(output, {"result": 1, "urls": [
            "https://gateway.example/api/v2/messages/inbox?attachments=0"
            "&modem_no=2&number=%2B12345&date_from=2026-01-01T00%3A52%3A00"]})

    def test_english_warnings(self):
        for text in ["Your prepaid balance is low.", "Insufficient credit to send this SMS.",
                     "You have reached your spending limit.", "Your credit is running low.",
                     "Insufficient funds.", "LOW BALANCE", "Spending limit exceeded.",
                     "Out of credit.", "Your credit has been exhausted.",
                     "Not enough prepaid credit.", "Your limit has been reached.",
                     "Low\ncredit", "Your monthly spending limit is exceeded."]:
            with self.subTest(text=text):
                output = carrier([sms(text)])
                self.assertEqual(output["result"], 3)
                self.assertNotIn(text, json.dumps(output, ensure_ascii=False))

    def test_generic_mentions_and_topups_are_ignored(self):
        unrelated = [
            "Your remaining credit is 25 EUR.", "Your monthly limit is 500.",
            "Top-up successful. Low balance alerts remain active.",
            "Your credit has been restored. Low balance alerts remain active.",
            "Low credit alerts enabled.", "Low signal.", "Credit", "Insufficient"
        ]
        self.assertEqual(carrier([sms(text) for text in unrelated])["result"], 1)

    def test_recheck_sender_modem_age_and_future_locally(self):
        text = "Insufficient credit"
        ignored = [sms(text, number="Other"), sms(text, modem_no=1),
                   sms(text, receive_date="2025-12-31T23:51:59Z"),
                   sms(text, receive_date="2026-01-01T00:02:01Z")]
        self.assertEqual(carrier(ignored)["result"], 1)
        self.assertEqual(carrier([sms(text), sms(text, receive_date="2026-01-01T00:01:00Z")]
                                 + ignored)["result"], 3)

    def test_warning_requires_a_phrase(self):
        for text in ["Insufficient signal. Your credit is 25 EUR.",
                     "Not enough data. Check your balance.",
                     "Low signal. Check your credit.",
                     "Your credit is sufficient. The battery is low.",
                     "You reached support. Your limit is 500."]:
            with self.subTest(text=text):
                self.assertEqual(carrier([sms(text)])["result"], 1)

    def test_one_pattern_and_optional_exclusion(self):
        patterns = {m for m in MACROS if "CARRIER." in m and m.endswith(".REGEX}")}
        self.assertEqual(patterns, {"{$SMSEAGLE.CARRIER.PROBLEM.REGEX}",
                                    "{$SMSEAGLE.CARRIER.EXCLUDE.REGEX}"})
        only_credit = "(low credit|insufficient credit)"
        self.assertEqual(carrier([sms("LOW CREDIT")], problem=only_credit)["result"], 3)
        self.assertEqual(carrier([sms("Limit exceeded")], problem=only_credit)["result"], 1)
        self.assertEqual(carrier([sms("SIM blocked")], problem="SIM blocked")["result"], 3)
        confirmation = sms("Top-up successful. Low balance alerts remain active.")
        self.assertEqual(carrier([confirmation])["result"], 1)
        self.assertEqual(carrier([confirmation], exclude="")["result"], 3)
        self.assertEqual(carrier([confirmation, sms("Low credit")])["result"], 3)

    def test_invalid_expressions_and_safe_failures(self):
        for override in [dict(token=""), dict(problem=""), dict(problem=".*"),
                         dict(exclude="["), dict(problem="(low credit|)")]:
            with self.subTest(override=override):
                failure = carrier([], **override)
                self.assertIn("error", failure)
                self.assertEqual(failure["urls"], [])
        self.assertIn("error", carrier([sms("Low credit", receive_date="invalid")]))
        self.assertIn("error", carrier({"wrong": True}))
        self.assertIn("error", carrier([], enabled="yes"))
        self.assertIn("401", carrier([], status=401)["error"])
        self.assertIn("500", carrier([], status=500)["error"])

    def test_only_optional_inbox_denial_is_a_supported_state(self):
        response = carrier({"message": "access denied"}, status=403)
        self.assertEqual(response["result"], 2)
        mapping = next(m for m in T["valuemaps"] if m["name"] == CARRIER["valuemap"]["name"])
        labels = {m["value"]: m["newvalue"] for m in mapping["mappings"]}
        self.assertEqual(labels["2"], "Not enabled")
        self.assertNotEqual(labels["0"], labels["2"])
        self.assertIn("error", queue({}, status=403))
        self.assertEqual(set(labels), {"0", "1", "2", "3"})
        self.assertIn("error", execute(CARRIER["preprocessing"][0]["parameters"][0], "unknown"))


if __name__ == "__main__":
    unittest.main()
