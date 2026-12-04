<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix Synology Active Backup for Business Template</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Monitoring of Synology Active Backup for Business via SSH and SQLite</strong></p>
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
This template monitors Synology Active Backup for Business (ABB) by querying the internal SQLite databases via SSH. It automatically discovers backup tasks and devices, tracks backup status, transferred data, duration, and alerts on failures or missed backups.

Only actively assigned devices are monitored -- removed or orphaned VMs are automatically excluded.

Backup age uses the last fully successful completed device backup (status 2),
independently of the latest attempt. Starting a backup does not reset its age or
produce an age measured from the Unix epoch when the current end time is zero.
Failed, cancelled, warning and partially successful attempts retain their own
status alerts and do not reset the successful-backup age. A device with no recorded
successful backup continues to alert. The age threshold remains unchanged.

Run the SQL regression check with `python3 tests/test_backup_age.py` from this directory.

## Requirements
- **Zabbix 7.0+** with SSH agent support
- **Synology DSM 7.0+** with Active Backup for Business installed
- SSH access to Synology NAS with a dedicated monitoring user
- `sqlite3` binary available on the NAS (included by default in DSM)
- `sudo` configured for passwordless `sqlite3` access

## Installation

### 1. Create a dedicated monitoring user
In DSM Control Panel > User & Group, create a new user (e.g., `zabbix`):
- Add to the `administrators` group (required for SSH access on DSM)
- Deny access to all DSM applications (restricts web UI permissions)

<div align="center">
    <img src="./.readme/screen/DSM_user.png" alt="DSM User Creation" width="500">
</div>

### 2. Enable SSH
In DSM Control Panel > Terminal & SNMP > Terminal, enable SSH service.

### 3. Configure passwordless sudo for sqlite3
SSH into the NAS as an admin user and create a sudoers rule:
```bash
sudo tee /etc/sudoers.d/zabbix << 'EOF'
zabbix ALL=(ALL) NOPASSWD: /usr/bin/sqlite3
EOF
sudo chmod 440 /etc/sudoers.d/zabbix
```

**Important:** DSM updates may remove custom sudoers rules. To persist the configuration, create a triggered task in DSM Task Scheduler:
- **Event:** Boot-up
- **User:** root
- **Script:**
```bash
cat > /etc/sudoers.d/zabbix << 'EOF'
zabbix ALL=(ALL) NOPASSWD: /usr/bin/sqlite3
EOF
chmod 440 /etc/sudoers.d/zabbix
```
This ensures the sudo rule is re-applied automatically after every DSM update or reboot.

### 4. Import the Template
Download and import the [Synology ABB Template](./7.0/template_synology_abb_7.0.yaml) into your Zabbix server.

### 5. Link Template to Host
Assign the template to the Zabbix host representing your Synology NAS.

### 6. Configure Template Macros
Set the SSH credentials on the host:

<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$ABB.INTERVAL}` | `10m` | Optional override | Data collection interval. |
| `{$ABB.NO.BACKUP.WARN}` | `172800` | Optional override | Time in seconds after which missing backup triggers warning (default 48h). |
| `{$ABB.SSH.PASS}` | *(empty)* | Set a secret on the host | SSH password for the monitoring user on Synology NAS. |
| `{$ABB.SSH.USER}` | `zabbix` | Set for your environment | SSH username for the monitoring user on Synology NAS. |
| `{$ABB.VOLUME}` | `volume1` | Optional override | Synology storage volume where Active Backup data resides. |

<!-- INITMAX MACROS:END -->

## Monitoring scope

### Task discovery (LLD)
- Automatic discovery of all backup tasks
- Per-task: last status, success/warning/error count
- Per-task: start time, end time, duration

### Device discovery (LLD)
- Automatic discovery of all actively backed-up devices
- Per-device: last backup status, transferred bytes
- Per-device: start time, end time, duration
- Per-device: time since last backup

### Backup status codes

| Code | Status |
|------|--------|
| 1 | In progress |
| 2 | Successful |
| 3 | Cancelled |
| 4 | Failed |
| 5 | Warning |
| 8 | Partial success |

## Triggers

| Trigger | Severity |
|---------|----------|
| Backup FAILED on device | High |
| Backup WARNING on device | Warning |
| Backup CANCELLED on device | Warning |
| No backup for device in 48h | Warning |
| Task has errors | High |
| Pipeline reload failure (per task) | Warning |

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
