<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix FS Switch S3400 Template</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>SNMP monitoring of FS S3400 switches</strong></p>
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
SNMP v2c monitoring of FS S3400 series switches using standard IF-MIB, ENTITY-MIB and vendor OIDs (bundled in the template).

## What is monitored
- ICMP availability, packet loss and response time
- Network interfaces (LLD) - traffic, errors, discards and operational status
- CPU and memory utilization
- System information - name, uptime, contact, location
- PoE ports (LLD) - power and status
- Power supplies (LLD) - status

## Requirements
- **Zabbix 7.0 or higher**
- SNMP v2c enabled on the device
- Network access from the Zabbix server/proxy to the device on UDP/161

## Setup
1. Enable SNMP (v2c) on the device and set a read-only community string.
2. In Zabbix, add an **SNMP interface** to the host and set the community (default macro
   `{$SNMP_COMMUNITY}`).
3. Import [`template_fs_switch_s3400_7.0.yaml`](./7.0/template_fs_switch_s3400_7.0.yaml) and link the template to the host.
4. Adjust the threshold macros if needed:

<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$CPU.UTIL.CRIT}` | `90` | Retained; unused by checks | CPU utilization alarm threshold, in percent; the trigger expression determines the averaging or minimum-value window. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$ICMP_LOSS_WARN}` | `20` | Optional override | ICMP packet-loss warning threshold, in percent. This changes the loss alarm, not the polling interval. |
| `{$ICMP_RESPONSE_TIME_WARN}` | `0.15` | Optional override | ICMP response-time warning threshold, in seconds; 0.15 means 150 ms. |
| `{$IF.ERRORS.WARN}` | `2` | Optional override | Interface error-rate warning threshold. Its exact evaluation window and units follow the interface items and trigger expressions in the linked export; an interface-name context can override a base macro where the expression uses it. |
| `{$IF.UTIL.MAX}` | `90` | Retained; unused by checks | Maximum interface utilization, in percent, before the utilization alarm fires. An interface-name context can override the base value where supported by the trigger expression. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$IFCONTROL}` | `1` | Optional override | Controls interface link-down alarms: 1 enables them and 0 suppresses them. Where a trigger uses an interface-name context, set a contextual host macro to control that interface. |
| `{$MEMORY.UTIL.MAX}` | `90` | Optional override | Used-memory utilization alarm threshold, in percent. |
| `{$NET.IF.IFDESCR.MATCHES}` | `.*` | Optional override | Regular expression including the interface description in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$NET.IF.IFDESCR.NOT_MATCHES}` | `DOES_NOT_MATCH` | Optional override | Regular expression excluding the interface description in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$NET.IF.IFNAME.MATCHES}` | `^(eth\|ge\|te\|xge\|port\|lag\|vlan)` | Optional override | Regular expression including the interface name in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$NET.IF.IFNAME.NOT_MATCHES}` | `^(Nu\|Lo\|Vl1$)` | Optional override | Regular expression excluding the interface name in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$POE.UTIL.WARN}` | `80` | Optional override | Power-over-Ethernet power utilization warning threshold, in percent. |
| `{$SNMP.TIMEOUT}` | `5m` | Optional override | Continuous SNMP-unavailability evaluation window for the availability alarm. This is a Zabbix history period, not an individual SNMP request timeout. |
| `{$TEMP.MAX.CRIT}` | `65` | Optional override | Critical temperature alarm threshold, in degrees Celsius. |
| `{$TEMP.MAX.WARN}` | `55` | Optional override | Warning temperature alarm threshold, in degrees Celsius. |

<!-- INITMAX MACROS:END -->

Interface discovery can be filtered via the `{$NET.IF.IFNAME.MATCHES}` /
`{$NET.IF.IFNAME.NOT_MATCHES}` (and `IFDESCR`) macros.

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
