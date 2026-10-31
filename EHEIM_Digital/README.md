<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix EHEIM Digital Template</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Auto-discovery & monitoring of EHEIM Digital aquarium devices</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#features"><strong>Features</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#installation"><strong>Installation</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
This template monitors various EHEIM Digital aquarium devices (chillers, feeders, LED controllers, filters, water quality sensors) via their HTTP API, providing automatic device discovery, operational status, and alerting.

## Features
- **Automatic device discovery** via EHEIM Digital API
- **Operational Mode Detection:** heating, cooling, or idle modes
- **Detailed Metrics:** temperature, feeder levels, pH status, UV service intervals, water conductance & pollution
- **Alert Triggers:** temperature thresholds, feeder levels, device communication issues

## Requirements
- **Zabbix 7.0+** with HTTP agent support
- Connectivity to EHEIM Digital API

## Installation

### 1. Import the Template
Download and import the [EHEIM Digital Template](./7.0/EHEIM_Digital_template.yaml) into your Zabbix server.

### 2. Configure Template Macros
Adjust template macros to match your environment:

<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$API.HOST}` | `192.168.1.1` | Set for your environment | Local API endpoint (IP or URL). Change if the API runs elsewhere. |
| `{$API.NO.DATA}` | `15m` | Optional override | Time (e.g. 15m) after which missing data will be treated as a problem. |
| `{$API.NO.DATA.MSTR}` | `5m` | Optional override | Time (e.g., 5m) after which nodata is raised for the master item. Should be shorter than LLD. |
| `{$API.PASS}` | *(empty)* | Set a secret on the host | EHEIM Digital API password. Set it as a secret macro on the host; no password is included in the export. Change a factory password via the [/changeauth endpoint](https://api.eheimdigital.com/docs/eheim_digital_api/changeauth). |
| `{$API.USER}` | `api` | Set for your environment | Username for the EHEIM Digital API. |
| `{$AQUAALERT.MAX.POLLUTION}` | `90` | Optional override | Max. water pollution level (%). Triggers when pollution exceeds this percentage. |
| `{$AQUAALERT.SERVICE.SENSOR}` | `5` | Optional override | Min. days until sensor service. Triggers when remaining days drop below this value. |
| `{$AQUAALERT.SERVICE.WATERCHANGE}` | `5` | Optional override | Min. days until water change. Triggers when remaining days drop below this value. |
| `{$FILTER.MEASUREMENT}` | `litres` | Optional override | Expected measurement unit: "litres" or "gallons" |
| `{$FILTER.MODEL}` | `600T` | Optional override | Filter model: "700", "600T", "450", or "350" |
| `{$FILTER.SERVICE.TIME}` | `30` | Optional override | Remaining filter-service days. Triggers when the calculated “service time” of an EHEIM filter drops below this number of days. |
| `{$MAX.PH}` | `7` | Optional override | Upper pH limit. Averages above this value are considered out of range. |
| `{$MAX.TEMP}` | `30` | Optional override | Upper temperature limit (°C). Average water temperature above this value raises an alert. |
| `{$MIN.FEEDER.FILL}` | `20` | Optional override | Minimum feeder fill (%). Triggers when the autofeeder’s fill level falls below this percentage. |
| `{$MIN.PH}` | `6.2` | Optional override | Lower pH limit. Averages below this value are considered out of range. |
| `{$MIN.TEMP}` | `20` | Optional override | Lower temperature limit (°C). Average water temperature below this value raises an alert. |
| `{$PH.SERVICE.TIME}` | `5` | Optional override | Remaining pH-probe service days. Triggers when the probe’s “service time” drops below this number of days. |
| `{$TEMP.AVG.TIME}` | `15m` | Optional override | Averaging window for temperature (time period used in temperature triggers). |
| `{$TRIGGER.PH.TIME}` | `4h` | Optional override | Averaging window for pH (time period used to check pH range). |
| `{$UV.SERVICE.TIME}` | `30` | Optional override | Remaining UV-unit service days. Triggers when time until next UV lamp service is below this number of days. |

<!-- INITMAX MACROS:END -->

### 3. Link Template to Host
Assign the imported template to your Zabbix host.

Metrics, triggers, and device discovery will automatically populate.

### Trigger links

The exported trigger URLs use `{$HOST.API}`, which is not defined in the export. Set this host macro to the EHEIM web-interface hostname or IP address, without a scheme, if you want those links to work. API collection itself uses `{$API.HOST}`.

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
