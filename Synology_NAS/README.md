<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix Synology DiskStation Template by SNMP</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Monitoring Synology DiskStation health and performance via SNMP walk + dependent items</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#setup"><strong>Setup</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
This template monitors Synology DiskStation via **SNMP** using **master walk items** with dependent items and LLD.
It follows the Synology DiskStation MIB Guide:
https://kb.synology.com/en-nz/DG/Synology_DiskStation_MIB_Guide/

## Requirements
- **Zabbix 7.0 or higher**
- Synology DiskStation with **SNMP enabled** (v2c or v3)
- Zabbix host with **SNMP interface** configured

## Setup
### 1. Enable SNMP on the DiskStation
Open **Control Panel → Terminal & SNMP**, enable SNMP, and set community/credentials.
Ensure SNMP is allowed through the DiskStation firewall.

### 2. Import and link the template
Import [`template_synology_diskstation_7.0.yaml`](./7.0/template_synology_diskstation_7.0.yaml) and link it to the host.

### 3. Set macros (optional)
Adjust thresholds according to your environment.

### Macros used
Defaults include all objects and exclude none. Set the `NOT_MATCHES` macros to a regex to exclude, or tighten `MATCHES` to include only what you want.

<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$CPU_IDLE_HIGH}` | `5` | Optional override | CPU idle critical threshold (%). Example: 3 Example: `3`. |
| `{$CPU_IDLE_WARN}` | `15` | Optional override | CPU idle warning threshold (%). Example: 10 Example: `10`. |
| `{$DISK_UTIL_HIGH}` | `90` | Optional override | Disk utilization critical threshold (%). Example: 95 Example: `95`. |
| `{$DISK_UTIL_WARN}` | `80` | Optional override | Disk utilization warning threshold (%). Example: 85 Example: `85`. |
| `{$HRSTORAGE.DESCR.MATCHES}` | `.*` | Optional override | LLD include filter for volumes ({#IFDESCR} regex). Example: ^/volume Example: `^/volume`. |
| `{$HRSTORAGE.DESCR.NOT_MATCHES}` | `^(Physical memory\|Virtual memory\|Cached memory\|Shared memory\|Memory buffers\|Swap space\|Available memory\|Free memory)$\|^/volume[^/]+/@appdata\|^/volume[^/]+/@docker` | Optional override | LLD exclude filter for volumes ({#IFDESCR} regex). Default excludes memory/swap entries and @appdata/@docker. Example: ^/volume1/.snapshot Example: `^/volume1/.snapshot`. |
| `{$HRSTORAGE.TYPE.MATCHES}` | `.*` | Optional override | LLD include filter for storage types ({#IFTYPE} regex). Default disabled; prefer {#IFDESCR}. Example: ^1\\.3\\.6\\.1\\.2\\.1\\.25\\.2\\.1\\.(1\|4\|9\|10)$ Example: `^1\.3\.6\.1\.2\.1\.25\.2\.1\.(1\|4\|9\|10)$`. |
| `{$HRSTORAGE.TYPE.NOT_MATCHES}` | `^$` | Optional override | LLD exclude filter for storage types ({#IFTYPE} regex). Default disabled; prefer {#IFDESCR}. Example: ^1\\.3\\.6\\.1\\.2\\.1\\.25\\.2\\.1\\.(2\|3\|8)$ Example: `^1\.3\.6\.1\.2\.1\.25\.2\.1\.(2\|3\|8)$`. |
| `{$ICMP_LOSS_WARN}` | `20` | Optional override | ICMP packet-loss warning threshold, in percent. This changes the loss alarm, not the polling interval. Example: `10`. |
| `{$ICMP_RESPONSE_TIME_WARN}` | `0.15` | Optional override | ICMP response-time warning threshold, in seconds; 0.15 means 150 ms. Example: `0.25`. |
| `{$IFNAME.MATCHES}` | `.*` | Optional override | LLD include filter for interfaces ({#IFNAME} regex). Example: ^(bond\|eth) Example: `^(bond\|eth)`. |
| `{$IFNAME.NOT_MATCHES}` | `^$` | Optional override | LLD exclude filter for interfaces ({#IFNAME} regex). Example: ^(lo\|veth) Example: `^(lo\|veth)`. |
| `{$SYNO_DEVICE.MATCHES}` | `.*` | Optional override | LLD include filter for devices ({#SNMPVALUE} regex). Example: ^sd Example: `^sd`. |
| `{$SYNO_DEVICE.NOT_MATCHES}` | `^$` | Optional override | LLD exclude filter for devices ({#SNMPVALUE} regex). Example: ^nvme Example: `^nvme`. |
| `{$SYNO_DISK_TEMP_WARN}` | `60` | Optional override | Disk temperature warning threshold (C). Example: 55 Example: `55`. |
| `{$SYNO_TEMP_WARN}` | `60` | Optional override | System temperature warning threshold (C). Example: 55 Example: `55`. |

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
