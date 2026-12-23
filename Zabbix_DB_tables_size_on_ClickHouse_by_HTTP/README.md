<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix DB tables size on ClickHouse by HTTP</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Monitors the size and growth of the tables of a Zabbix database in ClickHouse over the ClickHouse HTTP interface.</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#setup"><strong>Setup</strong></a> &nbsp;·&nbsp; <a href="#macros-used"><strong>Macros used</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->
<img src="./.readme/screen/dashboard.png" width="880">
<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
This template monitors the size and growth of the tables of a Zabbix database in ClickHouse: the OpenTelemetry tables and the history tables Zabbix 8.0 keeps there, and whatever else the database holds. One query of `system.tables` over the ClickHouse HTTP interface returns every table of the database; all items are calculated from that single result, and no table name is fixed in the template. The template includes:

- **Total size and growth** - the size on disk of all tables together and how much it changed over the last 24 hours
- **Automatic discovery of tables** controlled by the **{$TABLES.SIZE}** macro - only tables larger than this threshold get items of their own; the default `0` discovers every table that holds data
- **"Other" aggregate** - a discovered virtual table `other` sums all smaller tables, so the parts add up to the total
- **Growth per table** - the change of every discovered table over the last 24 hours
- **Compression, rows and parts** - the uncompressed size, the compression ratio, the number of rows and the number of active parts, per table and in total; the size items and the compression ratio of a table carry the tag `component: compression`
- **A trigger when the query stops returning data**, so a broken collection is never silent
- **A three-page dashboard**:
  - *Overview*: total size, change over 24 hours, number of tables, compression ratio, size by table (pie chart and stacked graph), largest and fastest growing tables
  - *Compression*: size on disk, uncompressed size and compression ratio in total and for every table side by side, uncompressed size and compression ratio by table over time
  - *Rows and parts*: rows and active parts in total and by table

Two exports are shipped with the same objects. They differ only in the dashboard:

| Export | Zabbix | Dashboard |
|---|---|---|
| [`7.0/`](./7.0/) | 7.0 to 7.4 | *Data overview* instead of the *Top items* lists, so on *Compression* the three numbers of a table are rows one below the other; daily change as a bar graph, no sparklines |
| [`8.0/`](./8.0/) | 8.0 and newer | *Top items* lists, on *Compression* three of them side by side with one row per table; sparklines in the value widgets and the other lists |

The official template *ClickHouse by HTTP* also discovers tables, of every database, with their bytes, parts and rows. This template adds the view of one database: the threshold with the `other` aggregate, the totals, the change over 24 hours, the compression and the dashboard. Its item keys start with `clickhouse.zbxdb.`, so both templates can be linked to the same host.

## Requirements
- **Zabbix 7.0 or higher**: the `7.0/` export for Zabbix 7.0 to 7.4, the `8.0/` export for 8.0 and newer
- **ClickHouse** whose `system.tables` has the columns `total_bytes_uncompressed` and `active_parts`, as 26.8 LTS has; its HTTP interface (port 8123) reachable from the Zabbix server or proxy that monitors the host
- A ClickHouse user that may see the tables of the database and may connect from the address of that Zabbix server or proxy
- No agent: the template uses HTTP agent items, which the Zabbix server or proxy runs

## Setup
### 1. Create a ClickHouse user for monitoring
On a ClickHouse server with SQL-driven access control, run as an administrator, with the address of the Zabbix server or proxy that monitors the host:
```sql
CREATE USER zbx_monitor IDENTIFIED BY '<password>' HOST IP '<zabbix-server-address>' SETTINGS PROFILE 'readonly';
GRANT SHOW TABLES ON zabbix.* TO zbx_monitor;
```
`system.tables` lists only the tables a user may see, so without the grant the template finds no tables. A user defined in `users.d` instead needs `<networks>` with the same address; it sees every table unless its grants say otherwise.

### 2. Test the query
Run it from the Zabbix server or proxy, with the ClickHouse address and the password from step 1:
```bash
curl -s -H 'X-ClickHouse-User: zbx_monitor' -H 'X-ClickHouse-Key: <password>' 'http://<clickhouse-address>:8123/' --get --data-urlencode "query=SELECT name, total_bytes FROM system.tables WHERE database = 'zabbix' FORMAT PrettyCompact"
```
A good answer is a table of the Zabbix tables with their sizes. An answer with `AUTHENTICATION_FAILED` means a wrong password or a user that may not connect from this address; an empty answer means the database has another name or the user lacks the grant from step 1.

### 3. Import the template
Import the export for your Zabbix version (**Data collection -> Templates -> Import**):

| Zabbix | Export |
|---|---|
| 7.0 to 7.4 | [7.0](./7.0/template_zabbix_db_tables_size_on_clickhouse_by_http_7.0.yaml) |
| 8.0 and newer | [8.0](./8.0/template_zabbix_db_tables_size_on_clickhouse_by_http_8.0.yaml) |

Link it to the host of the ClickHouse server and set `{$TABLES.CH.HOST}`, `{$TABLES.CH.USER}` and `{$TABLES.CH.PASSWORD}` on it, and `{$TABLES.CH.DATABASE}` when the database is not called `zabbix` (table below).

### 4. Check the result
The query runs every 15 minutes. **Monitoring -> Latest data**, tag `component: tables`, then shows the total size and the number of tables, the discovered tables appear after the second run, and the host has the dashboard *Zabbix DB tables size on ClickHouse*. The change over 24 hours counts from the first value until a day of history exists.

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional values unless your environment requires a change. Empty values are shown explicitly; credentials must be set as host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$TABLES.CH.DATABASE}` | `zabbix` | Optional override | Name of the Zabbix database in ClickHouse. Only its tables are read. |
| `{$TABLES.CH.HOST}` | *(empty)* | Set for your environment | Address of the ClickHouse server, as the Zabbix server or proxy that monitors the host reaches it. |
| `{$TABLES.CH.HTTP.PROXY}` | *(empty)* | Optional override | HTTP proxy for the requests to ClickHouse; empty means none. |
| `{$TABLES.CH.PASSWORD}` | *(empty, secret text)* | Set a secret on the host | Password of the ClickHouse user, sent in the header `X-ClickHouse-Key`. |
| `{$TABLES.CH.PORT}` | `8123` | Optional override | Port of the ClickHouse HTTP interface. |
| `{$TABLES.CH.SCHEME}` | `http` | Optional override | `http` or `https`, the scheme of the ClickHouse HTTP interface. |
| `{$TABLES.CH.USER}` | *(empty)* | Set for your environment | ClickHouse user from step 1, sent in the header `X-ClickHouse-User`. |
| `{$TABLES.SIZE}` | `0` | Optional override | Size in megabytes above which a table is discovered on its own; smaller tables are summed into `other`. `0` discovers every table that holds data. This is a discovery filter rather than an alarm threshold. |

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
