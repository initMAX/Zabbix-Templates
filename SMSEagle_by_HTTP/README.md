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
This template monitors SMSEagle SMS gateway devices (NXS, MHD series) using the SMSEagle HTTP API v2. It collects modem status, signal strength, SIM registration, message counters, firmware and support information, HA failover state, service statuses, and temperature sensor readings. The template uses a master item + dependent item architecture for efficient data collection, with LLD for automatic modem and temperature sensor discovery.

## Requirements
- **Zabbix 7.0+** with HTTP agent and Script item support
- SMSEagle device with **firmware 6.30+** (required for device/service/temperature endpoints)
- API v2 access token generated on the SMSEagle device
- Network connectivity from Zabbix server/proxy to the SMSEagle device (HTTPS recommended)

## Installation

### 1. Generate an API token on the SMSEagle device
1. Log in to the SMSEagle **Web-GUI**
2. On **SMSEagle 7.x**, open **Settings → Global settings → API → API v2** (`/settings/api/v2/`), click **Create API key**, and select its owner. On **6.x**, open **Users → Access to API → APIv2** for the selected user and generate a token.
3. Enable the key and grant only the following read permissions:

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

4. Optionally enable **Access to all users' resources** if you want to see message counts from all users. Otherwise counts are limited to the key owner's resources.
5. Copy the generated token -- you will need it in step 4. SMSEagle 7.x shows a new key only once.

### 2. Import the Template
Download and import the [SMSEagle by HTTP Template](./7.0/template_smseagle_http_7.0.yaml) into your Zabbix server.

### 3. Link Template to Host
Create a Zabbix host for your SMSEagle device and link the imported template.

To upgrade an existing installation, import the new YAML with **Update existing** and **Create new** enabled for items, discovery rules, triggers and value maps. Existing UUIDs and item keys are retained. Template revision **7.0-1** adds unknown/unavailable states while retaining existing item keys, UUIDs and unsigned numeric value types. Ordinary readings remain unchanged. It also replaces the misleading high-severity "modem not functional" alert for an administratively disabled modem with a warning when its enable state cannot be read. Missing message counts are rejected rather than replaced with zero. Nullable update/support flags and unrecognized HA roles have explicit Unknown values. Sensor status, sample progress and missing readings are monitored separately.

All 24 items and 15 item prototypes include descriptions shown in the Latest data hints. They explain the measurement, possible values, unavailable/default values, and related alarms. Both discovery rules and all 17 triggers/trigger prototypes also include descriptions. These distinguish administrative enable flags, SIM readiness, network registration, and actual message delivery.

Discovered items receive prototype changes on the next accepted discovery payload. Modem discovery discards unchanged payloads with a 1h heartbeat, so propagation can take up to an hour; Execute now alone does not bypass this filter.

### 4. Configure Template Macros
Set the required macros on the host level:

<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$HOST.API.SMSEAGLE}` | `192.0.2.1` | Set for your environment | IP address or hostname of the SMSEagle device API |
| `{$SCHEMA.API.SMSEAGLE}` | `https` | Optional override | API connection schema: http or https |
| `{$SMSE.MIN.SIGNAL.STRENGTH}` | `50` | Optional override | Minimum acceptable signal strength threshold (0-100) |
| `{$SMSEAGLE.ERROR.THRESHOLD}` | `5` | Optional override | Minimum message error count increase to trigger alert |
| `{$SMSEAGLE.NODATA.TIMEOUT}` | `75m` | Optional override | No data timeout (must be > DISCARD_UNCHANGED_HEARTBEAT 1h) |
| `{$SMSEAGLE.TEMP.HIGH}` | `60` | Optional override | High temperature threshold for sensor alerts (Celsius) |
| `{$TOKEN.API.SMSEAGLE}` | *(empty)* | Set a secret on the host | SMSEagle API access token (secret) |
| `{$SMSEAGLE.DEVICE.NODATA.TIMEOUT}` | `25h` | Optional override | No data timeout for support state (polled every 12h). |
| `{$SMSEAGLE.SENSOR.NODATA.TIMEOUT}` | `20m` | Optional override | Sensor status/reading timeout; must exceed 15m unchanged-value heartbeat and the gateway sampling interval. |

<!-- INITMAX MACROS:END -->

## Monitoring scope

### Messages
- Stored SMS/MMS counts: delivered, sent, inbox, outbox, error. These are folder counts, not lifetime totals or rates; cleanup can reduce them. WhatsApp, Signal and email use separate API methods and are outside this template.
- The complete counter response is validated before dependent items receive it. Missing, null, negative and invalid counters fail collection; they never become a fake zero.
- Message error increase detection compares successive successful polls. The error counter is stored on every poll so an unchanged count clears the increase condition on the next poll.

### Modem discovery (LLD)
- Automatic discovery of all modems in the device
- Per-modem: signal strength (%), SIM status, SIM network registration, modem enabled status
- Per-modem: IMEI, IMSI, phone number, network name
- A malformed modem inventory fails collection rather than becoming an empty LLD result. A valid empty inventory remains a count of zero, with no separate zero-modem alarm.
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
- Collected via a single Script item making 6 API calls
- Each status is **Enabled** (`1`), **Disabled** (`0`), or **Unknown** (`2`). Failed requests, non-200 responses and missing/null/invalid `enabled` fields become Unknown, with the error retained in the master item's result.
- `service.errors` counts failed status queries and raises a warning until valid readings resume. A valid `false` remains Disabled and does not count as a failed query. A timeout/failure of the whole collection script is detected by the same warning after the configured no-data timeout.
- These are administrative enabled flags. SMPP additionally exposes component/connection flags in the raw response; this template does not claim those components are healthy just because SMPP is enabled.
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

## API verification and scope

The template was checked against the [official API v2 OpenAPI contract](https://www.smseagle.eu/docs/apiv2/openapi.yaml) and read-only responses from firmware 7.0.2. The [vendor release history](https://www.smseagle.eu/software-updates/) identifies device/service/temperature endpoints added in 6.30 and support-status fixes in 7.0.0. Firmware 6.30+ remains the documented minimum; older firmware was not available for a live device test.

Other documented read methods include user counts, SMS usage by period/modem, calls by status, WhatsApp/Signal/email counters and digital I/O. They are optional scope extensions, not collected by this SMS/MMS gateway-health template. API permission failures must not be interpreted as absence of a feature.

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
