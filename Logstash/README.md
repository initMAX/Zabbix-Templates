<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix Logstash Template</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Monitoring of Logstash pipeline performance and node health via HTTP API</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#api-security-by-logstash-version"><strong>API security by Logstash version</strong></a> &nbsp;·&nbsp; <a href="#installation"><strong>Installation</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
This template monitors Logstash instances via the Logstash Monitoring API (HTTP). It collects node-level metrics including JVM performance, pipeline throughput, event processing, and overall health status.

## Requirements
- **Zabbix 7.0+** with HTTP agent support
- Logstash Monitoring API enabled and accessible from Zabbix server/proxy

## API security by Logstash version

| Logstash version | API security |
|------------------|-------------|
| 7.x (incl. 7.10.2) | No authentication available |
| 8.0 -- 8.6 | Limited / experimental only |
| 8.7+ | `api.auth.type: basic` supported |
| 8.8+ | Stable + TLS support |

## Installation

### 1. Enable the Logstash Monitoring API
Edit `/etc/logstash/logstash.yml` and configure the HTTP API:
```yaml
api.http.host: "0.0.0.0"
api.http.port: 9600
```

For Logstash **8.7+**, enable authentication (recommended):
```yaml
api.auth.type: basic
api.auth.basic.username: "zabbix"
api.auth.basic.password: "YourSecretPassword"
```

Restart Logstash after making changes:
```bash
sudo systemctl restart logstash
```

### 2. Import the Template
Download and import the [Logstash Template](./7.0/template_logstash_7.0.yaml) into your Zabbix server.

### 3. Link Template to Host
Assign the imported template to your Zabbix host representing the Logstash instance.

### 4. Configure Template Macros
Adjust template macros to match your environment:

<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$LOGSTASH.FD.WARN}` | `80` | Optional override | File descriptor usage warning threshold (%). |
| `{$LOGSTASH.HEAP.CRIT}` | `95` | Optional override | JVM heap usage critical threshold (%). |
| `{$LOGSTASH.HEAP.WARN}` | `80` | Optional override | JVM heap usage warning threshold (%). |
| `{$LOGSTASH.PORT}` | `9600` | Optional override | Logstash Monitoring API port. |

<!-- INITMAX MACROS:END -->

## Monitoring scope

### Node
- Logstash version, status (green/yellow/red), uptime
- Pipeline workers count, batch size
- Config reload successes and failures

### JVM
- Heap memory usage (used, max, percent)
- Non-heap memory usage
- Thread count (current, peak)
- Garbage collection (young/old generation count and time)

### Process
- CPU percent and load average (1m, 5m, 15m)
- Open / max file descriptors with usage percentage
- Virtual memory

### Events (global)
- Events in, out, filtered (rate)
- Event processing duration (rate)

### Pipeline discovery (LLD)
- Automatic discovery of all pipelines
- Per-pipeline: events in/out/filtered, duration, queue events, queue type
- Per-pipeline: reload successes and failures

## Triggers

| Trigger | Severity |
|---------|----------|
| Status is not green | High |
| JVM heap usage > warning threshold | Warning |
| JVM heap usage > critical threshold | High |
| File descriptors running low | Warning |
| Logstash restarted (uptime reset) | Info |
| Config reload failure | Warning |
| Pipeline reload failure (per pipeline) | Warning |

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
