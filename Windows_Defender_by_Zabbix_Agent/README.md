<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix Windows Defender Template</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Monitoring Microsoft Windows Defender via Zabbix Agent</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#what-is-monitored"><strong>What is monitored</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#setup"><strong>Setup</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
This template monitors Microsoft Windows Defender on Windows hosts via Zabbix Agent (active and
passive checks). Protection status and signature/scan health are derived from the
`MSFT_MpComputerStatus` WMI/PowerShell data, and Defender security events are read from the Windows
Event Log. The event part is based on the Zabbix
[community template](https://github.com/zabbix/community-templates/tree/main/Operating_Systems/Windows/template_windows_defender_and_antimalware_eventlog_monitoring/6.0).

## What is monitored
- **Protection states** - Real-Time, Anti-Virus, Anti-Spyware, Behavior Monitor, IOAV, NIS and
  On-Access protection (enabled/disabled).
- **Signatures** - AntiVirus / AntiSpyware / NIS signature age and last-updated time.
- **Scans** - last quick scan and full scan age; scan started / completed / cancelled / failed.
- **Threats & events** - malware detected, action taken / failed / critically failed, suspicious
  behavior and history cleared (from the Defender event log).
- **Health** - overall Defender healthy state, engine and real-time-protection failures, signature
  update failures, platform out of date, antimalware and Defender service state.

## Requirements
- **Zabbix 7.0 or higher**
- Windows host with **Zabbix Agent or Agent 2** (active checks recommended for the event-log items)
- Microsoft Windows Defender / antimalware enabled on the host

## Setup
1. Import [`template_windows_defender_7.0.yaml`](./7.0/template_windows_defender_7.0.yaml) and link
   it to the Windows host monitored by Zabbix Agent (with active checks enabled).
2. Adjust the host macros if needed:

<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$AV_EVENTLOG}` | `Microsoft-Windows-Windows Defender/Operational` | Optional override | Windows Event Log channel read by the Defender event items. The default is the Defender Operational channel. |
| `{$AV_SOURCE}` | *(empty)* | Optional override | Optional event-source filter for Defender Event Log items. An empty value leaves the source filter unset; the literal string None would filter for that source name. |
| `{$FULL.SCAN.AGE.LIMIT}` | `5` | Optional override | Maximum age of the last full Defender scan, in days. The alarm excludes the sentinel value representing a scan that has never run. |
| `{$QUICK.SCAN.AGE.LIMIT}` | `3` | Optional override | Maximum age of the last quick Defender scan, in days. The alarm excludes the sentinel value representing a scan that has never run. |
| `{$SIGNATURE.AGE.LIMIT}` | `90` | Optional override | Maximum Defender signature age, in days, before the signature-age alarm fires. |

<!-- INITMAX MACROS:END -->

3. Make sure the agent can read the Defender status (`MSFT_MpComputerStatus`) and the Windows event
   log. After a couple of polling intervals the data appears in **Monitoring -> Latest data**.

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
