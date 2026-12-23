<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Proxmox Backup Server by HTTP</h1>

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
- Per datastore: high space usage, error reported, estimated full within `{$PBS.DATASTORE.ESTFULL.MIN.WARN}`
  (7 days), latest backup too old, no backup groups, failed backups in the last 24h (HIGH)

A dashboard **Proxmox Backup Server overview** is included. The page *Overview* shows the state of
the server in one row (API status, version, kernel, uptime, CPU, memory, root filesystem), the
usage, the latest backup age and the failed backups of every datastore, the problems, and graphs of
the datastore space, CPU and memory. The page *Datastores* lists every item of every datastore with
the selected one in detail, and graphs of the backups, their size and duration and of the garbage
collection. In the `7.0/` export the datastore lists are *Data overview* tables and the detail is a
graph of the selected item.

## Requirements
- **Zabbix 7.0 or higher**: the `7.0/` export for Zabbix 7.0 to 7.4, the `8.0/` export for 8.0 and newer
- Proxmox Backup Server **3.x or 4.x** (tested)
- Network access from the Zabbix server/proxy to the PBS API port (default `8007`)
- An API token with read-only (`Audit` / `DatastoreAudit`) privileges

## Setup
### 1. Create a monitoring user and API token
On the PBS host, as root, create a user, give it and its token read-only access to the system and the datastores, and generate the token:
```bash
proxmox-backup-manager user create zabbix@pbs --comment "Zabbix monitoring"
proxmox-backup-manager user generate-token zabbix@pbs monitoring
for auth in 'zabbix@pbs' 'zabbix@pbs!monitoring'; do
    proxmox-backup-manager acl update / Audit --auth-id "$auth"
    proxmox-backup-manager acl update /datastore DatastoreAudit --auth-id "$auth"
    proxmox-backup-manager acl update /system Audit --auth-id "$auth"
done
```
`generate-token` prints the secret in `value` once; keep it for step 4. The same can be done in the web UI under **Configuration -> Access Control** (user, API token, permissions `/` Audit, `/datastore` DatastoreAudit, `/system` Audit, propagate on).

### 2. Test the token from the Zabbix server or proxy
```bash
curl -k -H 'Authorization: PBSAPIToken=zabbix@pbs!monitoring:<secret>' https://<pbs-host>:8007/api2/json/version
```
A good answer is JSON with `"data"` and the PBS `version`. `401` means a wrong token ID or secret, a timeout means the port 8007 is not reachable from this machine.

### 3. Import the template
Import the export for your Zabbix version, [7.0](./7.0/template_proxmox_backup_server_by_http_7.0.yaml) for Zabbix 7.0 to 7.4 or [8.0](./8.0/template_proxmox_backup_server_by_http_8.0.yaml) for 8.0 and newer, where the dashboard lists the datastores as Top items (**Data collection -> Templates -> Import**), and link it to a host that stands for the PBS. The host needs no interface.

### 4. Set the host macros
Set `{$PBS.URL.HOST}`, `{$PBS.TOKEN.ID}` (`zabbix@pbs!monitoring`) and `{$PBS.TOKEN.SECRET}` on the host; the other macros are thresholds, see the table below. `{$PBS.DATASTORE.PUSE.MAX.WARN}` and `{$PBS.BACKUP.AGE.WARN}` take a datastore as context, e.g. `{$PBS.BACKUP.AGE.WARN:"backup-fast"}`.

### 5. Check the result
Within five minutes **Monitoring -> Latest data** of the host shows the API status `200`, the host metrics and the discovered datastores, and the host has the dashboard *Proxmox Backup Server overview*. The item *Estimated full date* stays `0` until PBS has about a month of usage history; that is expected on a new datastore.

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$PBS.BACKUP.AGE.WARN}` | `25h` | Optional override | Maximum age of the latest backup. Override per datastore via context, e.g. {$PBS.BACKUP.AGE.WARN:"backup-fast"}. |
| `{$PBS.CPU.UTIL.MAX.WARN}` | `90` | Optional override | Host CPU utilization warning threshold in percent. |
| `{$PBS.DATASTORE.ESTFULL.MIN.WARN}` | `7d` | Optional override | A datastore estimated to be full within this time raises a problem. Override per datastore via context, e.g. {$PBS.DATASTORE.ESTFULL.MIN.WARN:"backup-fast"}. |
| `{$PBS.DATASTORE.PUSE.MAX.WARN}` | `90` | Optional override | Maximum used datastore space in percentage. |
| `{$PBS.MEMORY.UTIL.MAX.WARN}` | `90` | Optional override | Host memory utilization warning threshold in percent. |
| `{$PBS.ROOT.PUSE.MAX.WARN}` | `90` | Optional override | Root filesystem utilization warning threshold in percent. |
| `{$PBS.TOKEN.ID}` | `USER@REALM!TOKENID` | Set a secret on the host | API token ID for stateless access to the REST API. |
| `{$PBS.TOKEN.SECRET}` | *(empty)* | Set a secret on the host | Secret key of the API token. |
| `{$PBS.URL.HOST}` | `<SET PBS HOST>` | Set for your environment | The hostname or IP address of the Proxmox Backup Server API host. |
| `{$PBS.URL.PORT}` | `8007` | Set for your environment | The API uses HTTPS and listens on port 8007 by default. |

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
