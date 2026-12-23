<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix Template SMSEagle by HTTP</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Monitoring SMSEagle SMS gateway devices via HTTP API v2</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#installation"><strong>Installation</strong></a> &nbsp;·&nbsp; <a href="#monitoring-scope"><strong>Monitoring scope</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
This template monitors SMSEagle SMS gateway devices (NXS, MHD series) using the SMSEagle HTTP API v2. The host dashboard shows modem readiness, queued messages, signal strength, recent errors and current problems. Additional checks can track prepaid credit, delivery reports, SMS usage and queued calls. It collects modem status, signal strength, SIM registration, message counters, firmware and support information, HA failover state, service statuses, and temperature sensor readings. The template uses a master item + dependent item architecture for efficient data collection, with LLD for automatic modem and temperature sensor discovery.

## Requirements
- **Zabbix 7.0+** with HTTP agent and Script item support
- SMSEagle device with **firmware 6.30+** (required for device/service/temperature endpoints)
- API v2 access token generated on the SMSEagle device
- Network connectivity from Zabbix server/proxy to the SMSEagle device (HTTPS recommended)

## Installation

### 1. Generate an API token on the SMSEagle device
1. Log in to the SMSEagle **Web-GUI**
2. On **SMSEagle 7.x**, open **Settings → Global settings → API → API v2** (`/settings/api/v2/`), click **Create API key**, and select its owner. On **6.x**, open **Users → Access to API → APIv2** for the selected user and generate a token.
3. Enable the key and grant the following read permissions for standard monitoring.

   **Messages** section:
   - `GET` **Count messages**

   **Modem** section:
   - `GET` **Get full modem information**

   **Device** section:
   - `GET` **Get HA failover state**
   - `GET` **Get device support information**
   - `GET` **Get device software version information**
   - `GET` **Get SNMP service status**
   - `GET` **Get MQTT service status**
   - `GET` **Get Email2SMS service status**
   - `GET` **Get Email2SMS Poller service status**
   - `GET` **Get data connection information**
   - `GET` **Get SMPP service status**
   - `GET` **Get status of temperature sensor**
   - `GET` **Get last reading from temperature sensor**

4. Use one dedicated read-only monitoring key owned by the account that sends notifications. Compare the counts with that account's message folders. A successful response can omit messages from other users. Only enable **Access to all users' resources** when monitoring across accounts is required and authorized. The standard checks need no permission to read individual messages or send SMS. All optional checks use this same API key.
5. Copy the generated token -- you will need it in step 4. SMSEagle 7.x shows a new key only once.

> [!WARNING]
> **The Read SMS/MMS messages permission gives the key holder access to message contents.** Grant this permission only when you need [carrier warnings](#optional-carrier-warnings), [prepaid credit](#prepaid-sim-credit) or [delivery reports](#delivery-reports). Anyone with this key can read messages within the account's scope, including unrelated messages. The sender and text filters in Zabbix do not limit that permission. The Zabbix server or proxy processes visible messages in each enabled check's time window. The template retains derived measurements and status codes only.
>
> Leave individual message access off for standard monitoring. Turning off all three checks stops their requests. Revoke the permission separately on the gateway to remove access.

| Optional feature | Extra read permission | Default | Request frequency when enabled |
|---|---|---|---|
| Carrier warnings | Messages → Read SMS/MMS messages | Off | Every minute per modem |
| Prepaid credit | Messages → Read SMS/MMS messages | Off | Every 30 minutes per modem, independent of the USSD schedule |
| Delivery reports | Messages → Read SMS/MMS messages | Off | Two requests every 5 minutes per modem |
| SMS usage | Modem → Get SMS used count | Off | Up to two requests every 15 minutes per modem |
| Voice and TTS queue | Calls → Get calls list | Off | One request per minute for the device |

**Get calls list** also exposes phone numbers and call details such as TTS text. Enable it only if required. No template feature requires permission to send SMS, issue USSD requests or place calls.

### 2. Import the Template
Download and import the [SMSEagle by HTTP Template](./7.0/template_smseagle_http_7.0.yaml) into your Zabbix server.

### 3. Link Template to Host
Create a Zabbix host for your SMSEagle device and link the imported template.

To upgrade to **7.0-2**, import the YAML with **Update existing** and **Create new** enabled for templates, items, discovery rules, triggers, value maps and template dashboards. Keep the existing host linked. The export retains all previous UUIDs and item keys.

Revision **7.0-2** adds readiness and capacity alarms, SIM and operator change events, SMPP component checks, queue age, rolling error counts and optional monitoring described above. Standard collection adds one gateway-wide outbox count and two count requests per modem each minute. Check the gateway clock, time zone and account visibility after import.

Open **Monitoring → Hosts → Dashboards → SMSEagle overview**. The **Gateway** page summarizes standard checks. The **Optional SIM checks** page shows credit, validity, usage and delivery trends once enabled. An empty graph means there are no measurements for the selected period. Check the status in **Latest data** before interpreting old measurements.

Revision **7.0-1** adds unknown/unavailable states while retaining existing item keys, UUIDs and unsigned numeric value types. Ordinary readings remain unchanged. It also replaces the misleading high-severity "modem not functional" alert for an administratively disabled modem with a warning when its enable state cannot be read. Missing message counts are rejected rather than replaced with zero. Nullable update/support flags and unrecognized HA roles have explicit Unknown values. Sensor status, sample progress and missing readings are monitored separately.

All 37 items and 44 item prototypes include descriptions shown in the Latest data hints. They explain the measurement, possible values, unavailable/default values, and related alarms. Both discovery rules and all 45 triggers/trigger prototypes also include descriptions. These distinguish administrative enable flags, SIM readiness, network registration, and actual message delivery.

Discovered items receive prototype changes on the next accepted discovery payload. Modem discovery discards unchanged payloads with a 1h heartbeat, so propagation can take up to an hour; Execute now alone does not bypass this filter.

### 4. Configure template macros

Set the gateway address and secret token on the host. New settings use the `{$SMSEAGLE.*}` prefix. The existing `{$HOST.API.SMSEAGLE}`, `{$SCHEMA.API.SMSEAGLE}`, `{$TOKEN.API.SMSEAGLE}` and `{$SMSE.MIN.SIGNAL.STRENGTH}` names are retained so existing host overrides continue to work.

<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$HOST.API.SMSEAGLE}` | `192.0.2.1` | Set for your environment | Gateway hostname or IP address, optionally followed by a port. |
| `{$SCHEMA.API.SMSEAGLE}` | `https` | Optional override | API URL scheme. Use https when available. Use http only on a trusted network. |
| `{$SMSE.MIN.SIGNAL.STRENGTH}` | `50` | Optional override | Minimum acceptable modem signal strength in percent (0 to 100). |
| `{$SMSEAGLE.ERROR.THRESHOLD}` | `5` | Optional override | Minimum increase in the gateway error count that raises a warning. |
| `{$SMSEAGLE.NODATA.TIMEOUT}` | `75m` | Optional override | Time without data before alerting. Set above the 1h heartbeat for unchanged values. |
| `{$SMSEAGLE.TEMP.HIGH}` | `60` | Optional override | High temperature threshold in degrees Celsius. |
| `{$TOKEN.API.SMSEAGLE}` | *(empty)* | Set a secret on the host | Monitoring API token. Set a secret value on the host. |
| `{$SMSEAGLE.DEVICE.NODATA.TIMEOUT}` | `25h` | Optional override | Time without support status data before alerting. Set above the 12h polling interval. |
| `{$SMSEAGLE.SENSOR.NODATA.TIMEOUT}` | `20m` | Optional override | Time without sensor updates before alerting. Set above both the 15m heartbeat and the gateway sampling interval. |
| `{$SMSEAGLE.OUTBOX.AGE.MIN}` | `5m` | Optional override | Minimum age of queued messages before alerting. Use a duration from 1m to 365d, for example 5m, 65m or 1h. |
| `{$SMSEAGLE.UTC.OFFSET}` | `local` | Optional override | A poller is the process on the Zabbix server or proxy that queries the gateway. Use local if both share a time zone. Prague (Czechia) and Warsaw (Poland) use +01:00 in winter and +02:00 in summer. Adjust fixed offsets (±HH:MM) manually. |
| `{$SMSEAGLE.MODEM.ERROR.THRESHOLD}` | `1` | Optional override | Minimum increase in the error count on one modem that raises a warning. |
| `{$SMSEAGLE.MESSAGES.NODATA}` | `5m` | Optional override | Time without outbox age, modem counts, recent error counts or carrier check results before alerting. Set above 1m. |
| `{$SMSEAGLE.CARRIER.SENDER}` | *(empty)* | Optional filter | Optional exact sender ID or number. Leave empty to match text from any sender on the selected modem. |
| `{$SMSEAGLE.CARRIER.ENABLED}` | `0` | Optional, off by default | Set to 1 to add carrier SMS alerts to standard monitoring. At 0, this check does not read SMS. Credit and delivery have independent switches. You can set this per modem. SMS read permission lets the API key holder read message contents. |
| `{$SMSEAGLE.CARRIER.PROBLEM.REGEX}` | `\b((low\|insufficient\|not enough\|out of) (prepaid )?(credit\|balance\|funds)\|no (credit\|funds) left\|(credit\|balance\|funds) (is \|are \|has been \|have been )?(running low\|too low\|low\|exhausted\|depleted\|insufficient)\|(reached\|exceeded) (your \|the )?((daily\|monthly\|spending\|credit\|service\|sms) ){0,2}limit\|limit (has been \|is )?(reached\|exceeded))\b` | Optional override | Match a complete carrier warning such as low credit or limit exceeded. Use a case-insensitive JavaScript regular expression. |
| `{$SMSEAGLE.CARRIER.EXCLUDE.REGEX}` | `\b(top[ -]?up (was \|is \|has been )?(successful\|confirmed\|completed)\|topped up\|credit (was \|has been )?(added\|restored)\|low (credit\|balance) alerts? (enabled\|activated))\b` | Optional override | Ignore matching confirmations. Leave empty to disable the exclusion filter. |
| `{$SMSEAGLE.MODEMS.EXPECTED}` | `1` | Optional override | Minimum number of installed modems. Include disabled slots reported by the gateway. |
| `{$SMSEAGLE.MODEMS.MIN.READY}` | `1` | Optional override | Minimum number of ready modems. Increase this to protect required redundancy. |
| `{$SMSEAGLE.CREDIT.SENDER}` | *(empty)* | Optional override | Optional exact sender of balance replies. Leave empty when the operator uses changing numbers. Use a precise balance pattern. Supports modem number contexts. |
| `{$SMSEAGLE.CREDIT.BALANCE.REGEX}` | `\b(?:balance\|remaining credit\|credit balance)\s*(?:is\|:\|=)?\s*([0-9]+(?:[.,][0-9]+)?)(?![0-9]\|[.,][0-9]\|\s+[0-9]{3}\b)` | Optional override | Case-insensitive JavaScript pattern. Group 1 must capture the amount without grouping separators. Use a dot or comma as the decimal separator. Supports modem number contexts. |
| `{$SMSEAGLE.CREDIT.EXPIRY.REGEX}` | `\b(?:valid (?:until\|through)\|expires(?: on)?)\s*:?\s*([0-9]{1,4}[-./][0-9]{1,2}[-./][0-9]{1,4})\b` | Optional override | Group 1 captures the expiration date. Clear this value for operators that return only a balance. Supports modem number contexts. |
| `{$SMSEAGLE.CREDIT.DATE.ORDER}` | `DMY` | Optional override | Expiration date order: DMY, MDY or YMD. Use a four-digit year. Supports modem number contexts. |
| `{$SMSEAGLE.CREDIT.MIN}` | `50` | Optional override | Warn below this amount in the units reported by the operator. Set 0 to suppress the low balance alert. Supports modem number contexts. |
| `{$SMSEAGLE.CREDIT.DAYS.MIN}` | `30` | Optional override | Warn when fewer calendar days remain. Use 0 to disable this warning. Supports modem number contexts. |
| `{$SMSEAGLE.CREDIT.MAX.AGE}` | `48h` | Optional override | Maximum reply age (1h to 7d). Set longer than the gateway schedule. Determines the inbox search window and initial grace period. Supports modem number contexts. |
| `{$SMSEAGLE.CREDIT.ENABLED}` | `0` | Optional, off by default | Set to 1 to add SIM credit monitoring. Inbox read permission allows the key holder to read SMS contents. Use only for prepaid SIMs with gateway-scheduled USSD replies. Supports modem number contexts. |
| `{$SMSEAGLE.ERROR.WINDOW}` | `15m` | Optional override | Rolling time window for messages in the error folder, from 1m to 1d. Supports modem number contexts. |
| `{$SMSEAGLE.ERROR.WINDOW.MAX}` | `3` | Optional override | Warn at this many recent errors on one modem. Set 0 to disable the rolling warning. Supports modem number contexts. |
| `{$SMSEAGLE.USAGE.ENABLED}` | `0` | Optional, off by default | Set to 1 to add SMS usage monitoring. Requires Get SMS used count. Supports modem number contexts. |
| `{$SMSEAGLE.CALLS.AGE}` | `5m` | Optional override | Warn about calls still queued this long after their due time. Range 1m to 7d. |
| `{$SMSEAGLE.CALLS.ENABLED}` | `0` | Optional, off by default | Set to 1 to add voice call queue monitoring. Requires Get calls list, which exposes call details including numbers and TTS text. |
| `{$SMSEAGLE.DELIVERY.WINDOW}` | `2h` | Optional override | Look back this far for sent messages and errors. Range 1m to 1d. Must exceed the report timeout. Supports modem number contexts. |
| `{$SMSEAGLE.DELIVERY.WAIT}` | `15m` | Optional override | Minimum age of a pending delivery report before warning. Use a duration shorter than the delivery window. Supports modem number contexts. |
| `{$SMSEAGLE.DELIVERY.ENABLED}` | `0` | Optional, off by default | Set to 1 to add SMS delivery monitoring. The Read SMS/MMS messages permission gives the key holder access to message contents. Supports modem number contexts. |

<!-- INITMAX MACROS:END -->

## Monitoring scope

### Filtering items and problems

Open **Monitoring → Latest data** and select the gateway. Use the tag name `SMSEagle` and a group value. For example, combine `SMSEagle: Credit` with `Modem: 2` to inspect the second SIM. Use `SMSEagle: Calls` to show the call queue. Tags filter data. Host macros such as `{$SMSEAGLE.CALLS.ENABLED}` control collection.

| Tag name | Values | Purpose |
|---|---|---|
| `SMSEagle` | `Calls`, `Carrier`, `Credit`, `Delivery`, `Messages`, `Usage` | Messaging, voice and prepaid checks |
| `SMSEagle` | `Firmware`, `HA`, `Modems`, `Sensors`, `Services`, `Support` | Device health and configuration |
| `SMSEagle` | `Raw` | Additional tag for collection items with history disabled |
| `Modem`, `Sensor` | Discovered number | Select one modem or sensor |
| `Service` | `SMPP`, `MQTT`, `SNMP`, `Data connection`, `Email2SMS`, `Email2SMS poller` | Select a gateway service |
| `scope` | `availability`, `capacity`, `notice`, `performance` | Filter problems by impact |

Item and trigger names begin with `SMSEagle:`. For discovered items the modem or sensor precedes the measurement, for example `SMSEagle: Modem #2: SIM credit balance`. The dashboard uses the same names. Technical keys and UUIDs are unchanged.

**Upgrade note.** Update external dashboards, saved filters and action conditions that match old item names or tags such as `SMSE`, `Calls`, `Credit`, `RAW` or `Temperature`. Use the group tags above and `Sensor` for the sensor number. Import template dashboards together with the items so the graph filters stay in sync.

### Messages
- Stored SMS/MMS counts: delivered, sent, inbox, outbox, error. These are folder counts, not lifetime totals or rates; cleanup can reduce them. WhatsApp, Signal and email use separate API methods and are outside this template.
- The complete counter response is validated before dependent items receive it. Missing, null, negative and invalid counters fail collection; they never become a fake zero.
- Message error increase detection compares successive successful polls. The error counter is stored on every poll so an unchanged count clears the increase condition on the next poll.
- The gateway-wide error threshold defaults to five. A separate per-modem trigger defaults to one new error. Both may fire for the same burst. A rejection outside the gateway may leave its error count unchanged.

### Outbox age

Set `{$SMSEAGLE.OUTBOX.AGE.MIN}` to a whole number followed by `s`, `m`, `h`, `d` or `w`. The default is `5m`. For a 65-minute threshold, use `65m`. Existing overrides without a suffix still count as minutes.

Every minute, `messages.outbox.overdue` checks `GET /api/v2/messages/count/outbox` with `date_to` set to the current time minus `{$SMSEAGLE.OUTBOX.AGE.MIN}`. A positive result raises a warning. A valid zero clears it. An HTTP error or a malformed count fails the check. The outbox check and each modem's counters have separate no-data warnings after five minutes by default.

- A [Zabbix poller](https://www.zabbix.com/documentation/7.0/en/manual/config/items/itemtypes/script) is the process on the server or proxy that requests the count. With `local`, the cutoff uses the time zone of the machine running this process.
- Firmware 7.0.4 interprets the filter in gateway local time. Keep both clocks synchronized. Use `local` when the Zabbix server or proxy shares the gateway time zone. If the time zones differ, set the current UTC offset of the gateway. For Prague and Warsaw, change a fixed offset from `+01:00` to `+02:00` in spring and back to `+01:00` in autumn.
- The filter uses the gateway's message timestamp. Check schedules and retries before treating an old entry as a failure. A busy queue of recent messages alone should not trigger the warning.
- An empty outbox only means that no visible messages remain queued. Use delivery reports and a destination check when testing end-to-end delivery.

### Optional carrier warnings

A registered modem can have good signal while the operator refuses SMS because the SIM has insufficient credit or a spending limit. Some operators report this only by an incoming SMS. The check is **off by default** and requires no external forwarder.

#### Enable one SIM

You do not need to know the operator's phone number. If the sender changes, leave `{$SMSEAGLE.CARRIER.SENDER}` empty. One expression matches the warning phrase. An optional exception skips confirmations. Any sender can match, so verify the SMS before acting on it.

1. Review the [SMS access warning](#1-generate-an-api-token-on-the-smseagle-device). If you need this feature, grant **Read SMS/MMS messages** to the existing monitoring key in `{$TOKEN.API.SMSEAGLE}`. Use HTTPS and limit the account scope.
2. Set `{$SMSEAGLE.CARRIER.PROBLEM.REGEX}` to match whole warning phrases from your operator. Use JavaScript regular expressions without enclosing slashes. Matching ignores case and treats consecutive spaces, tabs and line breaks as one space. If `{$SMSEAGLE.CARRIER.EXCLUDE.REGEX}` matches the same SMS, the check ignores that message. Leave the exclusion empty if unnecessary. Invalid expressions and expressions that match an empty string fail the check.
3. For a stable sender only, you can narrow the request with `{$SMSEAGLE.CARRIER.SENDER:"2"}` on modem 2. Use the exact ID or number, including any leading plus sign. A sender ID alone cannot authenticate an SMS.
4. To enable only modem 2, leave `{$SMSEAGLE.CARRIER.ENABLED}` at `0` and set the host macro `{$SMSEAGLE.CARRIER.ENABLED:"2"}` to `1`. To enable every modem, set the unqualified macro to `1`. Check **Latest data → SMSEagle: Modem #2: Carrier warning check**. If the key lacks permission, the item reports **Not enabled** and retries on the next poll.

| Macro | Purpose | Example override |
|---|---|---|
| `{$SMSEAGLE.CARRIER.PROBLEM.REGEX}` | Match warning phrases | `(insufficient credit\|low credit\|balance is low\|limit exceeded)` |
| `{$SMSEAGLE.CARRIER.EXCLUDE.REGEX}` | Ignore confirmations | `(top-up successful\|credit restored)` |

For credit alerts alone, use `(low credit|insufficient credit|credit is low)`. The defaults cover English credit, balance and spending-limit warnings. Adjust the phrases to your operator's wording and test them against both warnings and confirmations.

| Incoming SMS on the selected modem | Result with shipped defaults |
|---|---|
| `Your prepaid balance is low.` | Warning candidate |
| `Insufficient credit to send this SMS.` | Warning candidate |
| `You have reached your spending limit.` | Warning candidate |
| `Insufficient signal. Your credit is 25 EUR.` | Ignored |
| `Your remaining credit is 25 EUR.` | Ignored |
| `Top-up successful. Low balance alerts remain active.` | Ignored by the exclusion |
| `Your monthly limit is 500.` | Ignored |

#### When an alert opens

The script requests the last ten minutes from `GET /api/v2/messages/inbox` with `modem_no`, `date_from` and `attachments=0`. It adds `number` only when a sender is configured. It rechecks the modem, receipt time and any configured sender locally. The Zabbix server or proxy processes the text in memory and only makes GET requests.

The item uses JavaScript preprocessing and the *SMSEagle carrier check* value map. Only these unsigned numeric states are stored.

| Value | Display | Meaning |
|---|---|---|
| `0` | Disabled | Monitoring is off for this modem. No inbox request is made. |
| `1` | No recent match | The check succeeded and found no matching warning in the last ten minutes. |
| `2` | Not enabled | The gateway refused the inbox request with HTTP 403. Check the key's permissions if monitoring is intended. |
| `3` | Warning detected | A recent SMS matched the configured warning rules. |

- A 403 on this optional request keeps the item supported. It cannot raise a carrier or missing-data alarm or clear a previously confirmed warning. Standard monitoring endpoints treat 403 as an error.
- The trigger requires the sequence `1 → 3 → 3`. A clean poll establishes the baseline. Two consecutive matching polls then confirm a warning, normally one minute apart. A warning present at startup or immediately after a 403 appears in Latest data without opening a problem. The check must return to `1` before another warning can open a new problem. Several warnings during one continuous matching period count as one incident.
- Other HTTP errors or invalid data fail the check. The missing-data warning defaults to five minutes. Check the token scope, clock, time zone and regular expressions. Gaps longer than the ten-minute lookback can miss warnings.
- Once a warning opens, it stays open until an operator verifies service and closes it manually. A top-up confirmation or an expired message cannot prove delivery. Route alerts over an independent channel so an SMS outage cannot silence its own warning.

To change senders or patterns without evaluating existing alerts, turn the check off for one poll, verify `0` in Latest data, then enable the new settings. The warning filter does not extract a balance. Use the separate credit check below for a numeric value.

### Optional check states

Use host-level macros for your gateway. To override a setting for just one modem, append the numbered context, for example `{$SMSEAGLE.CREDIT.MIN:"2"}`. A modem without a specific override inherits the unqualified value. Carrier warning patterns are shared across modems. The credit patterns, thresholds and enable switches can differ by modem.

Credit, usage, delivery and calls return `0` **Disabled**, `1` **OK** or `2` **Not enabled**. HTTP 403 keeps these checks supported and suppresses their measurement alarms. Review the permission if you expected data. HTTP 401, server failures and malformed responses fail collection. The no-data warnings use 5 minutes for queued calls, 15 minutes for delivery, 45 minutes for usage and 90 minutes for credit.

Missing optional measurements are discarded. **An older value can remain in Latest data** after a permission change or a failed refresh. Always check the numeric state and timestamp. The carrier warning check has its own mapping above.

### Prepaid SIM credit

Leave this **off for postpaid plans**. Enable it only if your operator provides a balance inquiry and the gateway saves its reply to the inbox with a modem number and receipt time.

1. Check the operator's USSD code and terms. Run one inquiry on each selected modem and confirm the message format in the gateway inbox. Some carriers return a temporary USSD response only. This check needs a stored reply.
2. On the gateway, use [Automation → Periodic SMS](https://docs.smseagle.eu/en/docs/7.00/nxs-9750/08-automation.html) to schedule **USSD** for each prepaid modem. Select a specific modem for each rule. For example, schedule modem 1 at 08:00 and modem 2 at 08:05 daily. Zabbix only reads replies. Running an item manually never initiates a USSD inquiry.
3. Set the balance and optional date patterns on the host. Both are case-insensitive JavaScript regular expressions. Put the amount or date in capture group 1. Use `(?:...)` for additional groups. Amounts can contain a decimal comma or decimal point. Avoid thousands separators. Keep the sender blank for rotating IDs or enter one exact sender. A precise phrase helps avoid unrelated amounts.
4. Grant the read permission described above. Set `{$SMSEAGLE.CREDIT.ENABLED:"1"}` to `1`. Add `{$SMSEAGLE.CREDIT.ENABLED:"2"}` for a second prepaid SIM. Leave the template default at `0`.
5. In **Latest data**, filter by `SMSEagle: Credit`. Check the status, numeric balance, original reply time, expiration date and remaining days. If a carrier only reports a balance, set `{$SMSEAGLE.CREDIT.EXPIRY.REGEX}` to an empty string. This disables expiry evaluation while retaining balance and freshness checks.

The English defaults accept `Balance: 75.50 valid until 31-12-2027`. For [Vodafone Czech Republic](https://www.vodafone.cz/pece/vyuctovani-platby-kredit/dobijeni-kredit/aktualni-vyse-kreditu/), an example `*22#` reply is `Zustatek vaseho kreditu platneho do 31-12-2027 je 125.50 Kc.`. Set these **host overrides** for that wording. Use numbered contexts if the other SIM has a different carrier.

| Host macro | Example |
|---|---|
| `{$SMSEAGLE.CREDIT.BALANCE.REGEX}` | `\bZustatek vaseho kreditu\b.*?\bje\s+([0-9]+(?:[.,][0-9]+)?)\s*Kc\b` |
| `{$SMSEAGLE.CREDIT.EXPIRY.REGEX}` | `\bplatneho do\s+([0-9]{2}-[0-9]{2}-[0-9]{4})\b` |
| `{$SMSEAGLE.CREDIT.DATE.ORDER}` | `DMY` |

**SIM credit expiration available** displays `Available (1)` when the latest fresh balance includes a valid date. `Unavailable (0)` means the date is missing, invalid or disabled. Check the credit status and last update before using a previously stored date. **SIM credit days remaining** displays a count such as `373 days`. The `!days` unit keeps long periods in whole days without metric prefixes.

The template stores the balance as a number without a currency suffix. Set the low threshold in the operator's units. The default warning is below **50**. The expiration warning begins below **30 calendar days**. Days are computed in gateway local time. Zero means today and negative values mean expired. Set either threshold to `0` to disable its warning.

The collector searches the last `CREDIT.MAX.AGE` plus one day and selects the newest matching reply for that modem. A repeated poll preserves the original receipt time. The default maximum age is **48 hours**. Set it above your inquiry interval.

| Credit state | Interpretation |
|---|---|
| `3` Waiting for matching reply | No matching reply in the search window. A newly discovered item gets the configured grace period before a missing balance alerts. |
| `4` Stale reply | The latest matched message has reached the age limit. Its receipt time remains visible. No fresh balance is emitted. |
| `5` Check expiration format | The balance is fresh but the date is invalid or missing. Check the date order or clear the date pattern. Low balance alerts stay active. |

### Delivery reports

Set `{$SMSEAGLE.DELIVERY.ENABLED}` to `1` only if detailed status monitoring is needed. When supported by your operator, review **Settings → SMS / MMS → Messages → Delivery → Always request** on the gateway. Confirm that the account can see the outgoing messages.

The check reads the `sent` and `error` folders for the selected modem over a rolling two-hour window. It deduplicates message IDs across the two responses. The window must exceed the pending report wait (default `15m`). It does not fetch every individual message by ID.

- `delivery_ok` confirms delivery. `delivery_failed` and gateway sending errors are counted separately and raise separate warnings.
- `delivery_pending` counts as overdue after the wait. An overdue report means confirmation is missing.
- `sending_ok_no_report` raises no failure warning. `sending_ok`, `delivery_unknown` and other indeterminate statuses do not count as confirmed delivery.
- The latest failure code preserves `0`. `Unavailable` means the gateway supplied no numeric code. `No recent error` means no failure was found within the current window.

Counts reflect the visible records. Records can age out or be deleted. A cleared rolling alarm does not confirm delivery. For an end-to-end test, confirm receipt on the destination phone. A gateway can accept an SMS while an operator later rejects it because credit is too low, even with a registered modem and good signal.

### Usage, rolling errors and queued calls

- Enable `{$SMSEAGLE.USAGE.ENABLED}` for outgoing SMS units used today and this calendar month. The device's `modem/sms_used/sent` endpoint reports units by modem. Multipart messages can consume several units. Local midnight and the first day of the month define the periods.
- The standard rolling error check uses `messages/count/error` per modem. It warns at **3** visible errors in **15 minutes** by default. This complements the existing increase alarm. Use `{$SMSEAGLE.ERROR.WINDOW.MAX}` of `0` to suppress the rolling alarm.
- Enable `{$SMSEAGLE.CALLS.ENABLED}` to count queued calls, including text-to-speech. The overdue threshold is **5 minutes** from the later of creation and the scheduled call time. Future calls do not raise a warning. A completed call status cannot confirm that a recipient heard the message.

### Modem discovery (LLD)
- Automatic discovery of all modems in the device
- One `GET /api/v2/messages/count/?modem_no=N` request provides inbox, outbox, sent, delivered and error counters per modem. Unassigned messages may only appear in the overall counts. Compare modems to isolate a SIM-specific issue.
- Per-modem: signal strength (%), SIM status, SIM network registration, modem enabled status
- Per-modem inventory includes IMEI, IMSI, phone number and network name. A change between consecutive known IMSI values or network names creates an informational event. The next unchanged sample clears it.
- A ready modem must be enabled, have an operational SIM and be registered at home or roaming. Ready percentage uses all reported modems. Disabled modems are included in the denominator.
- A high alarm means no modem is ready. A capacity warning means at least one is ready but an enabled modem is unavailable or a configured minimum is unmet. For a two-modem gateway, set `{$SMSEAGLE.MODEMS.EXPECTED}` to `2` to catch a disappearing slot. Set `{$SMSEAGLE.MODEMS.MIN.READY}` to `2` only if both must be in service.
- A malformed modem inventory fails collection rather than becoming an empty LLD result. A valid empty inventory produces zero ready modems and raises a high-severity alarm.
- Phone-number availability depends on the SIM/carrier. The dedicated number method has the same limitation; switching to it does not guarantee a number.
- Disabled modems remain visible, but do not raise low-signal, SIM-status or registration alarms. A missing signal is shown as **Unavailable** (`101`, outside the valid 0-100% range), not as a numeric conversion error or a weak signal.
- Registration values include both `Denied` and the older `Registration Denied`, `Unset` (Unknown), and `Registered Emergency`. Emergency-only registration does not count as normal service.

### Device information
- Firmware version and update availability: `0` Up to date, `1` Update available, `2` Unknown. The API may return null without Internet access.
- Support package status: `0` Inactive (expired or no current package), `1` Active, `2` Unknown; missing/null dates display `unknown`. Unknown does not raise the inactive-support alarm.
- HA failover state: `0` Disabled, `1` Master, `2` Backup, `3` Fault, `4` Unknown. Unexpected states do not become invalid negative unsigned values.
- Separate warnings detect Unknown flags and missing monitoring data. The support timeout is 25h because the API is polled every 12h.

### Service statuses
- MQTT, SNMP, Data connection, Email2SMS, Email2SMS Poller, SMPP
- The [SMSEagle Email2SMS Poller](https://www.smseagle.eu/features/email-to-sms-poller/) runs on the gateway. It periodically checks an email inbox and converts new emails to SMS. Zabbix checks whether this service is enabled.
- Collected via a single Script item making 6 API calls
- Each status is **Enabled** (`1`), **Disabled** (`0`), or **Unknown** (`2`). Failed requests, non-200 responses and missing/null/invalid `enabled` fields become Unknown, with the error retained in the master item's result.
- `service.errors` counts failed status queries and raises a warning until valid readings resume. A valid `false` remains Disabled and does not count as a failed query. A timeout/failure of the whole collection script is detected by the same warning after the configured no-data timeout.
- SMPP has separate core, SQL, SMS and connection checks. An inactive or unknown component raises a warning only while SMPP is enabled. These flags use the existing status request.
- HTTP agent items use a 10-second timeout to allow for slower device responses.

### Temperature sensor discovery (LLD)
- Discovery probes IDs 1-4 (internal and external sensors). The API has no sensor-list method; sensor IDs outside this range are outside the default discovery scope.
- HTTP 404 means an absent sensor. HTTP 401/403/500, invalid JSON or an invalid enabled flag fail discovery instead of silently removing the inventory. Disabled sensors remain visible.
- Each sensor has raw readings, temperature (Celsius), optional humidity (%), status info, enabled state, connectivity state and gateway sample time.
- Missing/null/invalid temperature or humidity is discarded, not replaced with zero. A valid zero remains a measurement. An old stored value can remain visible with an older Last check time.
- Status is refreshed every 5m. Enabled values are `0` Disabled, `1` Enabled, `2` Unknown; connectivity values are `0` Disconnected, `1` Active, `2` Unknown.
- The high-temperature alarm requires an enabled, active sensor with recent valid temperature and an advancing sample timestamp. Separate warnings cover failed status collection, disconnection and stopped readings.
- Sample time is displayed in gateway local time. Repeated old timestamps are discarded so they cannot make a frozen sample appear fresh. The progress check starts after collection and does not establish the absolute age of the first sample or assume equal timezones.

## Triggers

| Trigger | Severity |
|---------|----------|
| No data from messages API | High |
| No data from modem API | High |
| Message errors increasing (>= threshold) | Warning |
| Messages waiting in outbox past the configured age | Warning |
| Outbox age check unavailable | Warning |
| Message errors increasing (per modem) | Warning |
| Message counts unavailable (per modem) | Warning |
| Carrier warning received (per modem, optional) | Average |
| Carrier check unavailable (per modem) | Warning |
| Firmware update available | Information |
| Support package inactive | High |
| HA failover in fault state | High |
| Service status queries failed or no data | Warning |
| Firmware update status unknown or no data | Warning |
| Support status unknown or no data | Warning |
| HA status unknown or no data | Warning |
| Modem enable state unknown (per modem) | Warning |
| Modem SIM status not operational (per modem) | Warning |
| Modem SIM not registered (per modem) | Average |
| Modem signal strength low (per modem) | Average |
| Temperature too high (per sensor) | Average |
| Sensor status unavailable (per sensor) | Warning |
| Sensor readings stopped (per sensor) | Warning |
| No ready modem | High |
| Reduced modem capacity | Warning |
| SIM identity or mobile network changed | Information |
| SMPP core, SQL, SMS service or connection unavailable | Warning |
| Too many recent errors or rolling count unavailable | Warning |
| Credit, delivery, SMS usage or voice queue collection unavailable | Warning |
| Low balance, approaching expiration or stale/missing credit reply | Warning |
| Unreadable credit expiration | Information |
| Failed delivery, sending failure or overdue delivery reports | Warning |
| Overdue queued calls | Warning |

## API verification and scope

The template was checked against the [official API v2 OpenAPI contract](https://www.smseagle.eu/docs/apiv2/openapi.yaml) and read-only responses from firmware 7.0.2 and 7.0.4. The [vendor release history](https://www.smseagle.eu/software-updates/) identifies device/service/temperature endpoints added in 6.30 and support-status fixes in 7.0.0. Upgrade and repeated import were verified on Zabbix 7.0.33 and 8.0.0. The optional carrier filter was tested with simulated inbox responses on Zabbix 8.0.0. Firmware 6.30+ remains the documented minimum; older firmware was not available for a live device test.

Offline regression tests execute the JavaScript embedded in the YAML with a fixed clock and simulated API responses. From this template directory run `python3 -B -m unittest discover -s tests -v` with PyYAML and Node.js installed. These tests require no credentials and send no messages. Live gateway coverage and simulated cases are distinct. Verify optional permissions, reply wording and delivery report behavior with your operator before relying on alerts.

## Gateway connectivity

Template and notification tests require a working mobile connection separately from access to the HTTP API. A queued SMS/call or a strong signal alone does not prove delivery. Check SIM readiness, network registration, and receipt on the destination phone. `CheckSecurity=0` only disables Gammu's PIN-status checks; it does not repair registration with the operator.

<!-- INITMAX FOOTER:BEGIN -->

---

## About initMAX

<div align="center">
    <a href="https://www.initmax.com"><img src="./.readme/logo/initmax-logo-framed.svg" alt="initMAX" width="180"></a>
</div>

initMAX is an international company with offices in **the United States**, **the Czech Republic**, and **Slovakia**. We deliver monitoring, cybersecurity, virtualization and PostgreSQL services across North America and Europe, and develop open-source tools and integrations for the Zabbix community.

We are a **Zabbix Premium Partner and Certified Trainer**, a **Proxmox Authorized Reseller and Training Partner**, a **Wazuh Gold Partner**, and a **CYBERTEC Partner**.

<p align="center">
    <img src="./.readme/logo/partners-row.svg" alt="Zabbix Premium Partner; Zabbix Certified Trainer; Proxmox Authorized Reseller; Proxmox Training Partner; Wazuh Gold Partner; CYBERTEC Partner" width="960">
</p>

<div align="center">
    <p>
        <a href="https://www.initmax.com/">
            <img alt="initMAX.com" src="./.readme/badge/footer-web.svg">
        </a>
        <a href="https://www.initmax.com/contact/" title="CZ telephone: +420 800 244 442">
            <img alt="CZ: +420 800 244 442" src="./.readme/badge/footer-phone-cz.svg">
        </a>
        <a href="https://www.initmax.com/contact/" title="US telephone: +1 (727) 350-9332">
            <img alt="US: +1 (727) 350-9332" src="./.readme/badge/footer-phone-us.svg">
        </a>
        <a href="mailto:info@initmax.com">
            <img alt="Email" src="./.readme/badge/footer-email.svg">
        </a>
    </p>
    <p>
        <a href="https://www.linkedin.com/company/initmax/">
            <img alt="LinkedIn" src="./.readme/badge/footer-linkedin.svg">
        </a>&nbsp;
        <a href="https://www.youtube.com/@initmax1">
            <img alt="YouTube" src="./.readme/badge/footer-youtube.svg">
        </a>&nbsp;
        <a href="https://www.facebook.com/initmax">
            <img alt="Facebook" src="./.readme/badge/footer-facebook.svg">
        </a>&nbsp;
        <a href="https://www.instagram.com/initmax/">
            <img alt="Instagram" src="./.readme/badge/footer-instagram.svg">
        </a>&nbsp;
        <a href="https://x.com/initmax">
            <img alt="X" src="./.readme/badge/footer-x.svg">
        </a>&nbsp;
        <a href="https://www.threads.com/@initmax">
            <img alt="Threads" src="./.readme/badge/footer-threads.svg">
        </a>&nbsp;
        <a href="https://github.com/initmax">
            <img alt="GitHub" src="./.readme/badge/footer-github.svg">
        </a>
    </p>
</div>

<div align="center"><sub><a href="./LICENSE.md">AGPLv3</a> &nbsp;·&nbsp; (c) 2021-2026 initMAX s.r.o.</sub></div>

<!-- INITMAX FOOTER:END -->
