<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix FreeIPA Server Template</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Monitoring FreeIPA Server health checks (draft)</strong></p>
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
This template monitors FreeIPA Server health checks via `ipa-healthcheck` JSON output collected by
Zabbix Agent. The raw JSON item is used as a master source for discovery and dependent items.

## Requirements
- **Zabbix 7.0 or higher**
- FreeIPA server with `ipa-healthcheck` installed
- Zabbix **Agent** or **Agent 2** running on the FreeIPA host
- Sudo rule allowing the agent to run `ipa-healthcheck` without password

## Setup
### 1. Install ipa-healthcheck (on the FreeIPA server only)
```bash
sudo dnf install ipa-healthcheck
```

### 2. Download agent config (pick Agent or Agent 2)
Download **only one** file name (`freeipa.conf`).

Zabbix Agent
```bash
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/FreeIPA_Server/7.0/freeipa.conf -O /etc/zabbix/zabbix_agentd.d/freeipa.conf
sudo chown zabbix:zabbix /etc/zabbix/zabbix_agentd.d/freeipa.conf
```

Zabbix Agent 2
```bash
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/FreeIPA_Server/7.0/freeipa.conf -O /etc/zabbix/zabbix_agent2.d/freeipa.conf
sudo chown zabbix:zabbix /etc/zabbix/zabbix_agent2.d/freeipa.conf
```

### 3. Allow ipa-healthcheck via sudo
Create the sudoers drop-in file on the FreeIPA server so the `zabbix` user can
run `/usr/bin/ipa-healthcheck` without a password. The file will be stored as
`/etc/sudoers.d/zabbix_scripts` and validated with `visudo`:
```bash
echo "zabbix ALL=(ALL) NOPASSWD: /usr/bin/ipa-healthcheck" | sudo tee /etc/sudoers.d/zabbix_scripts >/dev/null
Defaults:zabbix !requiretty
sudo chmod 440 /etc/sudoers.d/zabbix_scripts
sudo visudo -cf /etc/sudoers.d/zabbix_scripts
```

### 4. Restart agent
Zabbix Agent
```bash
sudo systemctl restart zabbix-agent
```
Zabbix Agent 2
```bash
sudo systemctl restart zabbix-agent2
```

### 5. Test item
Zabbix Agent
```bash
sudo -u zabbix zabbix_agent -t ipa.raw
```
Zabbix Agent 2
```bash
sudo -u zabbix zabbix_agent2 -t ipa.raw
```

The command runs the complete `ipa-healthcheck`, so it can take tens of seconds. Note how long it
takes: the template waits `{$FREEIPA.HEALTHCHECK.TIMEOUT}` (default `90s`) for the answer. If your
server needs longer, raise the macro on the host after linking the template. The timeout is sent
with every request, so nothing has to be changed in the agent configuration; Zabbix server, proxy
and agent must be version 7.0 or higher.

### 6. Import template
Import [`template_freeipa_server_7.0.yaml`](./7.0/template_freeipa_server_7.0.yaml) and link it to the FreeIPA host.

### 7. Configure collection validation

The template checks that the healthcheck payload is non-empty, contains known results,
and has valid source timestamps no older than 30 minutes (with a 5-minute future tolerance).
An empty, invalid or stale collection, or no collection result for 25 minutes, raises an alert.
A failed individual healthcheck is still a valid collection and is handled by its own trigger.

Collection validation accepts any non-empty set of valid, fresh healthcheck sources.
It does not require a fixed source list or alert when one specific source disappears.

### Discovery refresh

Use `{$FREEIPA.SOURCE.MATCHES}` (default `.*`) to include sources and
`{$FREEIPA.SOURCE.NOT_MATCHES}` (default `^$`) to exclude sources. Both conditions
must pass, so an exclusion takes precedence. For example, set `MATCHES` to
`^ipahealthcheck\.(meta\.services|ipa\.certs)$` to discover only services and IPA
certificates, or keep `.*` and set `NOT_MATCHES` to `^ipahealthcheck\.ipa\.files$`
to omit file checks. These are native LLD filters, evaluated after preprocessing.
Changes to filters take effect on the next discovery value that passes the heartbeat.
Existing objects filtered out follow the discovery rule's lost-resource settings.

Filtering discovered checks does not change collection validation or the aggregate
items calculated from the full raw payload. These filters select the discovered checks;
they do not require any specific source to be present in the collected data.

Raw healthcheck data is collected every 10 minutes. Discovery ignores per-run `uuid`,
`when` and `duration`, property/row ordering, and known changing success diagnostics:
filesystem free-space percentages and MiB values in recognized success messages and the CA-chain
expiration countdown without a diagnostic message. The 1-hour heartbeat then suppresses
unchanged discovery data. Changed identities, failures and meaningful diagnostic changes
pass immediately; status items continue to update on every collection.

Free-space values are normalized only for `SUCCESS` results at or above the configured
limit and with the exact recognized message. Limits, failed-check diagnostics and unknown
message formats are retained, so changes to those still reach discovery.

Details retain diagnostic fields, including distinct results sharing the same identity.
For duplicate identities the result item reports the worst severity. Rotated audit files
are still discovered; they are not silently filtered. A first collection after changing
preprocessing or restarting the server/proxy can pass before the heartbeat expires.

## Macro reference

<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$FREEIPA.HEALTHCHECK.TIMEOUT}` | `90s` | Optional override | Timeout of the `ipa.raw` item, which runs the complete `ipa-healthcheck`. Raise it on hosts where the run takes longer (slow or power-saving hardware); maximum `10m`. |
| `{$FREEIPA.SOURCE.MATCHES}` | `.*` | Optional override | Discover healthcheck sources matching this regular expression. Default includes all sources. |
| `{$FREEIPA.SOURCE.NOT_MATCHES}` | `^$` | Optional override | Do not discover healthcheck sources matching this regular expression. Default excludes no non-empty source. This filter does not change payload structure or freshness validation. |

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
