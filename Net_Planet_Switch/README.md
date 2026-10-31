<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix Template - Planet Switches</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Template for Planet switch monitoring</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#setup"><strong>Setup</strong></a> &nbsp;·&nbsp; <a href="#macro-reference"><strong>Macro reference</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description

Template for Planet switch monitoring

### Uses private Enterprise MIB:
| Model               | MIB OID                |
|:-------------------:|:----------------------:|
| SGS-5240-48T4X      | 1.3.6.1.4.1.10456.1    |
| XGS-5240-24X2QR     | 1.3.6.1.4.1.10456.100  |

## Requirements
 - Zabbix 6.0 or higher

## Setup
1\. Download and import template
  - [Planet_SGS-5240-48T4X](./6.0/Planet_SGS-5240-48T4X_by_SNMP.yaml)
  - [Planet_XGS-5240-24X2QR](./6.0/Planet_XGS-5240-24X2QR_by_SNMP.yaml)

2\. Assign to your monitored hosts

## Macro reference

<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$CPU.UTIL.CRIT}` | `90` | Optional override | CPU utilization alarm threshold, in percent; the trigger expression determines the averaging or minimum-value window. |
| `{$FAN_CRIT_STATUS:"critical"}` | `3` | Retained; unused by checks | SNMP state code associated with the "critical" fan/power-supply status in this export; it is a state mapping, not a percentage. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$FAN_CRIT_STATUS:"shutdown"}` | `4` | Retained; unused by checks | SNMP state code associated with the "shutdown" fan/power-supply status in this export; it is a state mapping, not a percentage. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$FAN_WARN_STATUS:"notFunctioning"}` | `6` | Retained; unused by checks | SNMP state code associated with the "notFunctioning" fan/power-supply status in this export; it is a state mapping, not a percentage. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$FAN_WARN_STATUS:"warning"}` | `2` | Retained; unused by checks | SNMP state code associated with the "warning" fan/power-supply status in this export; it is a state mapping, not a percentage. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$ICMP_LOSS_WARN}` | `20` | Optional override | ICMP packet-loss warning threshold, in percent. This changes the loss alarm, not the polling interval. |
| `{$ICMP_RESPONSE_TIME_WARN}` | `0.15` | Optional override | ICMP response-time warning threshold, in seconds; 0.15 means 150 ms. |
| `{$IF.ERRORS.WARN}` | `2` | Optional override | Interface error-rate warning threshold. Its exact evaluation window and units follow the interface items and trigger expressions in the linked export; an interface-name context can override a base macro where the expression uses it. |
| `{$IF.UTIL.MAX}` | `90` | Optional override | Maximum interface utilization, in percent, before the utilization alarm fires. An interface-name context can override the base value where supported by the trigger expression. |
| `{$IFCONTROL}` | `1` | Optional override | Controls interface link-down alarms: 1 enables them and 0 suppresses them. Where a trigger uses an interface-name context, set a contextual host macro to control that interface. |
| `{$MEMORY.UTIL.MAX}` | `90` | Optional override | Used-memory utilization alarm threshold, in percent. |
| `{$NET.IF.IFADMINSTATUS.MATCHES}` | `^.*` | Optional override | Regular expression including the administrative-status code in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$NET.IF.IFADMINSTATUS.NOT_MATCHES}` | `^2$` | Optional override | Regular expression excluding the administrative-status code in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$NET.IF.IFALIAS.MATCHES}` | `.*` | Optional override | Regular expression including the interface alias in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$NET.IF.IFALIAS.NOT_MATCHES}` | `CHANGE_IF_NEEDED` | Optional override | Regular expression excluding the interface alias in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$NET.IF.IFDESCR.MATCHES}` | `.*` | Optional override | Regular expression including the interface description in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$NET.IF.IFDESCR.NOT_MATCHES}` | `CHANGE_IF_NEEDED` | Optional override | Regular expression excluding the interface description in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$NET.IF.IFNAME.MATCHES}` | `^.*$` | Optional override | Regular expression including the interface name in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$NET.IF.IFNAME.NOT_MATCHES}` | `(^Software Loopback Interface\|^NULL[0-9.]*$\|^[Ll]o[0-9.]*$\|^[Ss]ystem$\|^Nu[0-9.]*$\|^veth[0-9a-z]+$\|docker[0-9]+\|br-[a-z0-9]{12})` | Optional override | Regular expression excluding the interface name in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$NET.IF.IFOPERSTATUS.MATCHES}` | `^.*$` | Optional override | Regular expression including the operational-status code in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$NET.IF.IFOPERSTATUS.NOT_MATCHES}` | `^6$` | Optional override | Regular expression excluding the operational-status code in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$NET.IF.IFTYPE.MATCHES}` | `.*` | Optional override | Regular expression including the interface-type code in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$NET.IF.IFTYPE.NOT_MATCHES}` | `CHANGE_IF_NEEDED` | Optional override | Regular expression excluding the interface-type code in interface discovery. A candidate must pass the include filters and must not match an exclusion filter. |
| `{$PSU_CRIT_STATUS:"critical"}` | `3` | Retained; unused by checks | SNMP state code associated with the "critical" fan/power-supply status in this export; it is a state mapping, not a percentage. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$PSU_CRIT_STATUS:"shutdown"}` | `4` | Retained; unused by checks | SNMP state code associated with the "shutdown" fan/power-supply status in this export; it is a state mapping, not a percentage. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$PSU_WARN_STATUS:"notFunctioning"}` | `6` | Retained; unused by checks | SNMP state code associated with the "notFunctioning" fan/power-supply status in this export; it is a state mapping, not a percentage. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$PSU_WARN_STATUS:"warning"}` | `2` | Retained; unused by checks | SNMP state code associated with the "warning" fan/power-supply status in this export; it is a state mapping, not a percentage. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$SNMP.TIMEOUT}` | `5m` | Optional override | Continuous SNMP-unavailability evaluation window for the availability alarm. This is a Zabbix history period, not an individual SNMP request timeout. |
| `{$TEMP.HIGH}` | `70` | Optional override | High-temperature alarm threshold, in degrees Celsius. The shipped Planet sensor trigger recovers 5 degrees below this value. |
| `{$TEMP_CRIT}` | `60` | Retained; unused by checks | Temperature alarm threshold, in degrees Celsius. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$TEMP_CRIT:"CPU"}` | `75` | Retained; unused by checks | Temperature alarm threshold, in degrees Celsius. Applies to the "CPU" sensor context. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$TEMP_CRIT_LOW}` | `5` | Retained; unused by checks | Temperature alarm threshold, in degrees Celsius. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$TEMP_CRIT_STATUS}` | `3` | Retained; unused by checks | Temperature status code used by the state alarm. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$TEMP_DISASTER_STATUS}` | `4` | Retained; unused by checks | Temperature status code used by the state alarm. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$TEMP_WARN}` | `50` | Retained; unused by checks | Temperature alarm threshold, in degrees Celsius. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$TEMP_WARN:"CPU"}` | `70` | Retained; unused by checks | Temperature alarm threshold, in degrees Celsius. Applies to the "CPU" sensor context. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |
| `{$TEMP_WARN_STATUS}` | `2` | Retained; unused by checks | Temperature status code used by the state alarm. **Not referenced by the shipped checks:** changing this retained setting has no effect on the exported collection, discovery filters or trigger expressions. |

<!-- INITMAX MACROS:END -->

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
