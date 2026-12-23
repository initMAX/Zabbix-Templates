"""Run the exported item scripts offline. No gateway or Zabbix login is required."""
import fnmatch
import json
import re
import unittest
from urllib.parse import unquote

if __package__:
    from .test_messages import EXPORT, ITEMS, MACROS, PROTOTYPES, T, execute
else:
    from test_messages import EXPORT, ITEMS, MACROS, PROTOTYPES, T, execute


SUFFIX = "[{#MODEM.NUMBER}]"
CREDIT = "modem.credit.info"
USAGE = "modem.usage.info"
DELIVERY = "modem.delivery.info"
CALLS = "calls.queue.info"
RECENT = "modem.messages.error.recent"
OPTIONAL = (CREDIT, USAGE, DELIVERY, CALLS)
NOW = "2026-12-23T12:00:00+01:00"
VODAFONE = dict(
    amount=r"\bZustatek vaseho kreditu\b.*?\bje\s+([0-9]+(?:[.,][0-9]+)?)\s*Kc\b",
    expiry=r"\bplatneho do\s+([0-9]{2}-[0-9]{2}-[0-9]{4})\b",
)


def collect(key, response, status=200, clock=NOW, **overrides):
    item = ITEMS[key] if key in ITEMS else PROTOTYPES[key + SUFFIX]
    params = {}
    for arg in item["parameters"]:
        name = re.sub(r':"\{#MODEM.NUMBER\}"', "", arg["value"])
        params[arg["name"]] = MACROS.get(name, "")
    params.update(url="https://gateway.invalid/", token="secret-for-test", modem="1")
    if key in OPTIONAL:
        params["enabled"] = "1"
    params.update(overrides)
    result = execute(item["params"], params, response, status, clock)
    if "result" in result and key in OPTIONAL:
        result["result"] = json.loads(result["result"])
    return result


def sms(text, when="2026-12-23T01:07:00+01:00", modem=1, sender="Network", mid=1):
    return dict(id=mid, number=sender, modem_no=modem, text=text, receive_date=when)


def preprocess(key, data):
    return execute(ITEMS[key]["preprocessing"][0]["parameters"][0], data)


class MetadataTest(unittest.TestCase):
    def test_group_and_instance_tags(self):
        items = T["items"] + [i for r in T["discovery_rules"] for i in r["item_prototypes"]]
        groups = {"Calls", "Carrier", "Credit", "Delivery", "Firmware", "HA", "Messages",
                  "Modems", "Sensors", "Services", "Support", "Usage"}
        for item in items:
            with self.subTest(key=item["key"]):
                tags = {(t["tag"], t["value"]) for t in item["tags"]}
                self.assertTrue(item["name"].startswith("SMSEagle: "))
                self.assertTrue(all(k and v for k, v in tags))
                self.assertEqual(len(tags), len(item["tags"]))
                self.assertEqual(sum(k == "SMSEagle" and v in groups for k, v in tags), 1)
                self.assertEqual(("SMSEagle", "Raw") in tags, item["history"] == "0")
                for tag, context in [("Modem", "{#MODEM.NUMBER}"), ("Sensor", "{#SENSOR.ID}")]:
                    self.assertEqual((tag, context) in tags, context in item["key"])
                if item["key"].startswith("calls."):
                    self.assertIn(("SMSEagle", "Calls"), tags)
                if item["key"].startswith("modem.credit."):
                    self.assertIn(("SMSEagle", "Credit"), tags)

    def test_problem_categories_and_scope(self):
        triggers = list(EXPORT["triggers"])
        for rule in T["discovery_rules"]:
            triggers.extend(rule.get("trigger_prototypes", []))
            for proto in rule["item_prototypes"]:
                triggers.extend(proto.get("trigger_prototypes", []))
        for trigger in triggers:
            with self.subTest(name=trigger["name"]):
                tags = {t["tag"]: t["value"] for t in trigger["tags"]}
                self.assertTrue(trigger["name"].startswith("SMSEagle: "))
                self.assertIn(tags["scope"], {"availability", "capacity", "performance", "notice"})
                self.assertTrue(tags["SMSEagle"])
                self.assertNotIn("SMSE", tags)

    def test_dashboard_patterns_match_exactly_one_series_per_modem(self):
        names = [i["name"].replace("{#MODEM.NUMBER}", "2") for i in PROTOTYPES.values()]
        for dashboard in T["dashboards"]:
            for page in dashboard["pages"]:
                for widget in page["widgets"]:
                    for field in widget.get("fields", []):
                        if ".items." in field["name"]:
                            pattern = field["value"]
                            self.assertEqual(len(fnmatch.filter(names, pattern)), 1, pattern)
                        if field["type"] == "ITEM":
                            self.assertIn(field["value"]["key"], ITEMS)


class PermissionsTest(unittest.TestCase):
    def test_disabled_does_not_issue_requests(self):
        for key in OPTIONAL:
            with self.subTest(key=key):
                item = ITEMS[key] if key in ITEMS else PROTOTYPES[key + SUFFIX]
                flag = next(a["value"] for a in item["parameters"] if a["name"] == "enabled")
                self.assertEqual(MACROS[flag.split(":")[0].rstrip("}") + "}"], "0")
                self.assertEqual(item["history"], "0")
                self.assertEqual(collect(key, None, enabled="0", token=""),
                                 {"result": {"state": 0}, "urls": []})

    def test_forbidden_maps_to_not_enabled_without_counts(self):
        for key in OPTIONAL:
            with self.subTest(key=key):
                result = collect(key, {}, 403)
                self.assertEqual(result["result"], {"state": 2})
                self.assertEqual(len(result["urls"]), 1)
                self.assertNotIn("secret-for-test", str(result))
                state = key.replace(".info", ".state")
                item = ITEMS[state] if state in ITEMS else PROTOTYPES[state + SUFFIX]
                mapping = next(m for m in T["valuemaps"] if m["name"] == item["valuemap"]["name"])
                self.assertIn({"value": "2", "newvalue": "Not enabled"}, mapping["mappings"])

    def test_failures_do_not_become_zero(self):
        for key in OPTIONAL + (RECENT,):
            for status, value in [(401, []), (502, []), (200, None), (200, {"text": "PRIVATE"})]:
                with self.subTest(key=key, status=status):
                    response = collect(key, value, status)
                    self.assertIn("error", response)
                    self.assertNotIn("PRIVATE", str(response))
        self.assertIn("error", collect(RECENT, {}, 403))

    def test_reject_invalid_settings_before_access(self):
        for key, args in [(CREDIT, {"amount": "("}), (CREDIT, {"age": "8d"}),
                          (CREDIT, {"expiry": ".*"}), (CREDIT, {"order": "DYM"}),
                          (CALLS, {"age": "0m"}), (DELIVERY, {"wait": "2h"}),
                          (USAGE, {"offset": "+14:15"}), (USAGE, {"enabled": "true"})]:
            with self.subTest(key=key, args=args):
                r = collect(key, [], **args)
                self.assertIn("error", r)
                self.assertEqual(r["urls"], [])


class CreditTest(unittest.TestCase):
    def test_expiration_display(self):
        days = PROTOTYPES["modem.credit.days" + SUFFIX]
        self.assertEqual(days["units"], "!days")
        self.assertEqual(days["value_type"], "FLOAT")
        flag = PROTOTYPES["modem.credit.has_expiry" + SUFFIX]
        mapping = next(m for m in T["valuemaps"] if m["name"] == flag["valuemap"]["name"])
        labels = {m["value"]: m["newvalue"] for m in mapping["mappings"]}
        self.assertEqual(labels, {"0": "Unavailable", "1": "Available"})
        for expiry, label in [(" valid until 31-12-2027", "Available"), ("", "Unavailable")]:
            result = collect(CREDIT, [sms("Balance: 25" + expiry)])["result"]
            self.assertEqual(labels[str(result["has_expiry"])], label)


    def test_prepaid_replies(self):
        for modem, balance in [(1, 125), (2, 240)]:
            text = ("Zustatek vaseho kreditu platneho do 31-12-2027 je "
                    f"{balance}.00 Kc. Dobijte si nejpozdeji den predem.")
            r = collect(CREDIT, [sms(text, modem=modem)], modem=str(modem), **VODAFONE)
            self.assertEqual(r["result"], dict(state=1, balance=balance, updated=1797984420,
                                               days=373, expiration="2027-12-31", has_expiry=1))
            self.assertIn("modem_no=" + str(modem), r["urls"][0])
            self.assertIn("date_from=2026-12-20T12:00:00", unquote(r["urls"][0]))
            self.assertNotIn(text, str(r))
        self.assertFalse(PROTOTYPES["modem.credit.balance" + SUFFIX].get("units"))
        self.assertEqual(PROTOTYPES["modem.credit.balance" + SUFFIX]["value_type"], "FLOAT")

    def test_zero_and_decimal_comma(self):
        for text, value in [("Balance: 0", 0), ("Remaining credit is 21,79", 21.79)]:
            result = collect(CREDIT, [sms(text)], expiry="")["result"]
            self.assertEqual(result, dict(state=1, balance=value, updated=1797984420, has_expiry=0))

    def test_no_partial_matches_for_grouped_amounts(self):
        for text in ["Balance: 1,000.00", "Balance: 10 000.00", "Balance: 1.000,00"]:
            self.assertEqual(collect(CREDIT, [sms(text)])["result"], {"state": 3})

    def test_newest_matching_message_not_last_array_entry(self):
        rows = [sms("Balance: 30", mid=5), sms("Balance: 40", mid=2),
                sms("Balance: 100", "2026-12-22T23:59:00Z"),
                sms("Balance: 1", "2026-12-23T10:00:00Z", modem=2),
                sms("Balance: 2", "2026-12-23T10:00:00Z", sender="Other"),
                sms("Balance: 7", "2026-12-23T12:01:00Z"), sms("Private code is 100")]
        for batch in [rows, rows[::-1]]:
            r = collect(CREDIT, batch, expiry="", sender="Network")
            self.assertEqual(r["result"]["balance"], 30)
            self.assertIn("number=Network", r["urls"][0])
            self.assertNotIn("Private", str(r))

    def test_polling_does_not_refresh_old_reply(self):
        rows = [sms("Balance: 12.50")]
        for time in [NOW, "2026-12-24T11:00:00Z"]:
            self.assertEqual(collect(CREDIT, rows, clock=time)["result"]["updated"], 1797984420)
        self.assertEqual(collect(CREDIT, rows, clock="2026-12-25T00:07:00Z")["result"],
                         {"state": 4, "updated": 1797984420})
        self.assertEqual(collect(CREDIT, rows, clock="2026-12-27T00:07:00Z")["result"], {"state": 3})
        self.assertEqual(collect(CREDIT, [])["result"], {"state": 3})

    def test_optional_expiry_and_invalid_dates(self):
        for value in ["31-02-2027", "29-02-2027", "14/10/27", "01-13-2027", ""]:
            r = collect(CREDIT, [sms("Balance 39 valid until " + value)])["result"]
            self.assertEqual(r, dict(state=5, updated=1797984420, balance=39, has_expiry=0))
        for order, date, days in [("DMY", "23.12.2026", 0), ("MDY", "12/22/2026", -1),
                                  ("YMD", "2027-01-01", 9)]:
            r = collect(CREDIT, [sms("Balance 12 expires on " + date)], order=order)["result"]
            self.assertEqual(r["days"], days)

    def test_dst_calendar_day_and_leap_year(self):
        for when, expiry in [("2026-03-29", "30-03-2026"), ("2028-02-28", "29-02-2028")]:
            clock = when + "T00:05:00+01:00"
            results = collect(CREDIT, [sms("Balance: 12 valid until " + expiry, clock)], clock=clock)
            self.assertEqual(results["result"]["days"], 1)

    def test_malformed_capture_or_timestamp(self):
        for kw in [{"amount": "Balance"}, {"amount": "Balance (.*)"}]:
            self.assertIn("error", collect(CREDIT, [sms("Balance one")], **kw))
        self.assertIn("error", collect(CREDIT, [sms("Balance 10", "invalid")]))


class AvailabilityTest(unittest.TestCase):
    def test_modem_health(self):
        good = dict(modem_no=1, modem_enabled=True, sim_status="Operational",
                    sim_network_registration_status="Registered Home")
        for diff, enabled, ready in [({"modem_enabled": False}, 1, 1),
                                     ({"sim_network_registration_status": "Registered Roaming"}, 2, 2),
                                     ({"sim_network_registration_status": "Registered Emergency"}, 2, 1),
                                     ({"sim_status": "Unknown"}, 2, 1)]:
            second = dict(good, modem_no=2, **diff)
            r = preprocess("modem.readiness", [good, second])
            self.assertEqual(json.loads(r["result"]), dict(enabled=enabled, ready=ready, percent=50 * ready))
        self.assertEqual(json.loads(preprocess("modem.readiness", [])["result"])["percent"], 0)
        self.assertIn("error", preprocess("modem.readiness", [{}]))

    def test_smpp_flags(self):
        for field in ("core_service", "sql_service", "sms_service", "smpp_connection"):
            for value, expected in [(True, 1), (False, 0), ("false", 2), (None, 2)]:
                self.assertEqual(preprocess("service.smpp." + field, {"smpp": {field: value}})["result"], expected)

    def test_calls_and_future_tts(self):
        old = "2026-12-23T09:00:00Z"
        rows = [dict(insert_date=old, text="Private TTS", number="person"),
                dict(insert_date=old, call_date="2026-12-23T12:05:01Z"),
                dict(insert_date=old, call_date="2026-12-23T10:55:01Z")]
        self.assertEqual(collect(CALLS, rows)["result"], {"state": 1, "total": 3, "overdue": 1})
        self.assertIn("error", collect(CALLS, [{"insert_date": "bad date"}]))

    def test_rolling_error_counter(self):
        r = collect(RECENT, {"error": 3}, offset="-03:30", window="65m")
        self.assertEqual(r["result"], 3)
        self.assertIn("date_from=2026-12-23T06:25:00&modem_no=1", unquote(r["urls"][0]))
        for val in [-1, 1.1, "0", None]:
            self.assertIn("error", collect(RECENT, {"error": val}))

    def test_calendar_usage_boundaries(self):
        r = collect(USAGE, {"sent": 6})
        self.assertIn("/sent/2026-12-23/2026-12-23?modem_no=1", r["urls"][0])
        self.assertIn("/sent/2026-12-01/2026-12-23?modem_no=1", r["urls"][1])
        r = collect(USAGE, {"sent": 0}, clock="2026-12-31T23:10:00Z")
        self.assertEqual(len(r["urls"]), 1)
        self.assertIn("/sent/2027-01-01/2027-01-01", r["urls"][0])
        self.assertEqual(r["result"], {"state": 1, "today": 0, "month": 0})
        self.assertIn("error", collect(USAGE, {"sent": -1}))


class ReportsTest(unittest.TestCase):
    def test_statuses_deduplication_and_zero_code(self):
        # The HTTP stub deliberately repeats the same records in both folders.
        rows = [dict(id=i, modem_no=1, status=state, sending_date="2026-12-23T10:45:00Z",
                     error_code=0, text="Sensitive", number="Private")
                for i, state in enumerate(["sending_ok_no_report", "delivery_ok", "delivery_pending",
                                           "delivery_failed", "sending_error", "error", "reserved",
                                           "sending_ok", "delivery_unknown", "future_flag"])]
        r = collect(DELIVERY, rows)
        self.assertEqual(r["result"], dict(state=1, delivered=1, failed=1, errors=2, pending=1,
                                           overdue=1, no_report=1, other=4, code="0"))
        self.assertNotIn("Private", str(r))
        self.assertEqual([u.split("/messages/")[1].split("?")[0] for u in r["urls"]], ["error", "sent"])

    def test_no_report_is_not_failed(self):
        row = dict(id=1, modem_no=1, status="sending_ok_no_report", sending_date="2026-12-23T10:55:00Z")
        r = collect(DELIVERY, [row, dict(row, id=2, status="delivery_pending"),
                               dict(row, id=3, status="delivery_failed", modem_no=2),
                               dict(row, id=4, status="delivery_failed", sending_date="2026-12-23T08:30:00Z")])
        self.assertEqual(r["result"], dict(state=1, delivered=0, failed=0, errors=0, pending=1,
                                           overdue=0, no_report=1, other=0, code="No recent error"))

    def test_last_error_with_missing_code(self):
        row = dict(id=1, modem_no=1, status="sending_error", error_code=350, insert_date="2026-12-23T10:30:00Z")
        rows = [dict(row, id=2, update_date="2026-12-23T10:51:00Z", error_code=None), row]
        self.assertEqual(collect(DELIVERY, rows)["result"]["code"], "Unavailable")
        self.assertIn("error", collect(DELIVERY, [{"id": 4, "modem_no": 1}]))


if __name__ == "__main__":
    unittest.main()
