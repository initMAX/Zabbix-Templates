<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix FirebirdDB Template</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Auto-discovery & deep monitoring of Firebird databases</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#installation"><strong>Installation</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
This template monitors Firebird databases (v3+) using **two lightweight Python helper scripts**:

* **`Firebird_Discovery.py`** – discovers every *.fdb* file (or aliases) and feeds them to Zabbix LLD.
* **`Firebird_Zabbix.py`** – collects more than 30 metrics per DB (I/O, memory, transactions, sweeps, encryption …).

All trigger thresholds are exposed as **user macros** so you can tune them per host. A pre-built dashboard is included next to graph prototypes.

## Requirements
- **Zabbix 7.0 or higher**
- Zabbix **Agent 2** (recommended) or Agent 1 on the DB host (or on a proxy that can reach the server)
- Firebird Server 3.x or newer (the scripts gracefully handle missing columns on older versions)
- Python 3 with the `firebirdsql` module (`pip install firebirdsql`)

## Installation
### 1 · Deploy the helper scripts
```bash
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/FirebirdDB/7.0/Firebird_Discovery.py -O /etc/zabbix/zabbix_agent2.d/Firebird_Discovery.py
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/FirebirdDB/7.0/Firebird_Zabbix.py   -O /etc/zabbix/zabbix_agent2.d/Firebird_Zabbix.py

# Make them executable (rwx for owner, rx for group)
sudo chmod 750 /etc/zabbix/zabbix_agent2.d/Firebird_*.py
# If you keep the default 750, make sure the files belong to root:zabbix
sudo chown root:zabbix /etc/zabbix/zabbix_agent2.d/Firebird_*.py
```
`750` = **rwx-r-x---** → *owner* can read/write/execute, *group* (zabbix) can read/execute, *others* – no access. If the files are not group‑owned by **zabbix**, use `755`.

### 2 · Add UserParameters
Create `/etc/zabbix/zabbix_agent2.d/FirebirdDB.conf` with:
```ini
# Metric collector
UserParameter=fbdb[*],/etc/zabbix/zabbix_agent2.d/Firebird_Zabbix.py   --host $1 --database $2 --user $3 --password $4 --check $5

# Low‑level discovery
UserParameter=firebird.discovery[*],/usr/bin/sudo /etc/zabbix/zabbix_agent2.d/Firebird_Discovery.py
```
Restart the agent:
```bash
sudo systemctl restart zabbix-agent2
```

### 3 · Grant sudo for `Firebird_Discovery.py`
```bash
cat <<'EOF' | sudo tee /etc/sudoers.d/zabbix-firebird >/dev/null
zabbix ALL=(ALL) NOPASSWD: /etc/zabbix/zabbix_agent2.d/Firebird_Discovery.py
EOF
sudo chmod 440 /etc/sudoers.d/zabbix-firebird
```

### 4 · Test keys
```bash
# Discovery
sudo -u zabbix zabbix_agent2 -t firebird.discovery
# One metric
sudo -u zabbix zabbix_agent2 -t fbdb[127.0.0.1,/var/lib/firebird/3.0/data/test.fdb,sysdba,masterkey,iostat_reads]
```
You should see valid JSON for discovery and a numeric value for the metric.

### 5 · Import the template & dashboard
Import [`Template_FirebirdDB.yaml`](./7.0/Template_FirebirdDB.yaml) (**contains graphs + dashboard**) and link it to your Firebird host. Metrics, triggers, graphs and the dashboard will appear automatically.

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$FB_CACHE_HIT_MIN}` | `90` | Optional override | Minimum acceptable cache hit ratio in percent |
| `{$FB_CRYPT_STATE_ALERT}` | `1` | Optional override | Crypt_state > this value means encrypt/decrypt in progress (FB4+) |
| `{$FB_FORCED_WRITES_DISABLED}` | `0` | Optional override | Value of MON$FORCED_WRITES that indicates it is OFF |
| `{$FB_LOCK_CONFLICTS_MAX}` | `0` | Optional override | Max allowed lock conflicts before alert |
| `{$FB_LONG_TXN_COUNT_MAX}` | `0` | Optional override | Allowed number of long running transactions (>300s) |
| `{$FB_REPLICA_MODE_ALERT}` | `2` | Optional override | Replica_mode value that indicates read-only replica (FB4+) |
| `{$FB_RESERVE_SPACE_DISABLED}` | `0` | Optional override | Value of MON$RESERVE_SPACE that indicates it is OFF |
| `{$FB_SWEEP_ACTIVE_SEC}` | `600` | Optional override | Seconds sweep may stay active before alert |
| `{$FB_TXN_GAP_MAX}` | `500000` | Optional override | Maximum allowed transaction gap (NEXT_TXN - OLDEST_ACTIVE) before alert |
| `{$FIREBIRD.CONNSTRING}` | `127.0.0.1` | Set for your environment | Firebird server connection string passed to the fbdb agent key; use the local server or the address required by the helper scripts. |
| `{$FIREBIRD.DB.MATCHES}` | `.+` | Optional override | Regular expression including database names in low-level discovery. A database must pass this filter and must not match the exclusion filter. |
| `{$FIREBIRD.DB.NOT_MATCHES}` | `^\s$` | Optional override | Regular expression excluding database names from low-level discovery. Exclusion takes precedence over the include filter. |
| `{$FIREBIRD.LLD.PATH}` | `<Firebird-DBs-Path-for-LLD>` | Set for your environment | Directory searched by the Firebird discovery helper for databases. Replace the export placeholder with the actual database directory and grant the monitoring process access. |
| `{$FIREBIRD.PASSWORD}` | *(empty)* | Set a secret on the host | Password of the Firebird monitoring account. Set it as a secret macro on the host; no password is included in the export. |
| `{$FIREBIRD.USER}` | `<Firebird-User>` | Set for your environment | Firebird monitoring username passed to the helper scripts. Replace the export placeholder with the intended database account. |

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
