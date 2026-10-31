<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix Proxmox Backup Server Template</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Agentless monitoring of Proxmox Backup Server via the HTTP API</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#what-is-monitored"><strong>What is monitored</strong></a> &nbsp;·&nbsp; <a href="#triggers"><strong>Triggers</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
This template monitors Proxmox Backup Server (PBS) over its REST API. It is agentless - all data is
collected by the Zabbix server (or proxy) using an API token, no external scripts or agent are
required on the PBS host.

See the [PBS API documentation](https://pbs.proxmox.com/docs/api-viewer/index.html) for details.

## What is monitored
- **API availability** - HTTP status of the `/version` endpoint, plus the PBS version string.
- **Host metrics** (`/nodes/localhost/status`) - CPU utilization, CPU cores, load average
  (1/5/15 min), memory total/used and utilization %, swap total/used, root filesystem total/used
  and utilization %, uptime and kernel version.
- **Datastores** - discovered automatically via low-level discovery (`/status/datastore-usage`).
  For each datastore: total/used/available space, used %, estimated full date, error state,
  garbage collection status (removed bytes, pending chunks) and configured GC schedule, backup
  group count, total snapshot count, total backup size, latest backup time/age/duration and the
  number of failed backups in the last 24 hours.

## Triggers
- API service not available (HIGH)
- High CPU utilization / High memory utilization / Root filesystem low on free space (WARNING)
- Host has been restarted (INFO)
- Per datastore: high space usage, error reported, estimated full within 7 days, latest backup too
  old, no backup groups, failed backups in the last 24h (HIGH)

A dashboard **Proxmox Backup Server overview** (API status, version, CPU, memory, uptime, and
per-datastore storage/backup graph prototypes) is included.

## Requirements
- **Zabbix 7.0 or higher**
- Proxmox Backup Server **3.x or 4.x** (tested)
- Network access from the Zabbix server/proxy to the PBS API port (default `8007`)
- An API token with read-only (`Audit` / `DatastoreAudit`) privileges

## Setup
### 1. Create a monitoring user and API token
For security reasons create a dedicated user under **Configuration -> Access Control - User
Management** and generate an API token for it. Assign these permissions to both the user and the
token:

| Path         | Role            | Propagate |
|--------------|-----------------|-----------|
| `/`          | `Audit`         | 1         |
| `/datastore` | `DatastoreAudit`| 1         |
| `/system`    | `Audit`         | 1         |

The `/system` Audit role is required for the host metrics (`/nodes/.../status`), `/datastore`
DatastoreAudit for the datastore and backup data.

### 2. Import the template
Import [`template_proxmox_backup_server_7.0.yaml`](./7.0/template_proxmox_backup_server_7.0.yaml)
and link it to the PBS host.

### 3. Configure host macros
Set the following macros on the host:

<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$PBS.BACKUP.AGE.WARN}` | `90000` | Optional override | Maximum age of the latest backup in seconds (default 25 hours). Override per datastore via context, e.g. {$PBS.BACKUP.AGE.WARN:"backup-fast"}. |
| `{$PBS.CPU.UTIL.MAX.WARN}` | `90` | Optional override | Host CPU utilization warning threshold in percent. |
| `{$PBS.DATASTORE.PUSE.MAX.WARN}` | `90` | Optional override | Maximum used datastore space in percentage. |
| `{$PBS.MEMORY.UTIL.MAX.WARN}` | `90` | Optional override | Host memory utilization warning threshold in percent. |
| `{$PBS.ROOT.PUSE.MAX.WARN}` | `90` | Optional override | Root filesystem utilization warning threshold in percent. |
| `{$PBS.TOKEN.ID}` | `USER@REALM!TOKENID` | Set a secret on the host | API token ID for stateless access to the REST API. |
| `{$PBS.TOKEN.SECRET}` | *(empty)* | Set a secret on the host | Secret key of the API token. |
| `{$PBS.URL.HOST}` | `<SET PBS HOST>` | Set for your environment | The hostname or IP address of the Proxmox Backup Server API host. |
| `{$PBS.URL.PORT}` | `8007` | Set for your environment | The API uses HTTPS and listens on port 8007 by default. |

<!-- INITMAX MACROS:END -->

`{$PBS.DATASTORE.PUSE.MAX.WARN}` and `{$PBS.BACKUP.AGE.WARN}` support per-datastore context, e.g.
`{$PBS.BACKUP.AGE.WARN:"backup-fast"}`.

### 4. Verify
After a couple of polling intervals the host should report the API status, host metrics and the
discovered datastores in **Monitoring -> Latest data**. The *Estimated full date* item stays at `0`
until PBS has collected enough usage history (roughly a month) to compute the projection; this is
expected on a fresh datastore.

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
