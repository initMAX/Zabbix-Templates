<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix DB tables size by Zabbix agent 2</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Checks and monitors the sizes of Zabbix database tables based on SQL query executed by Zabbix Agent 2.</strong></p>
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
This template monitors the size and growth of the tables of a Zabbix database on PostgreSQL, TimescaleDB hypertables included. One custom query of the Zabbix agent 2 PostgreSQL plugin (`zbxdb_tables.sql`) returns every table of the `public` schema; all items are calculated from that single result. The template includes:

- **Total size and growth** - the size of all tables together and how much it changed over the last 24 hours
- **Automatic discovery of tables** controlled by the **{$TABLES.SIZE}** macro - only tables larger than this threshold (default: 10 MB) get items of their own
- **"Other" aggregate** - a discovered virtual table `other` sums all smaller tables, so the parts add up to the total
- **Growth per table** - the change of every discovered table over the last 24 hours
- **TimescaleDB hypertables** - the size and number of compressed and uncompressed chunks, per hypertable and in total
- **A trigger when the query stops returning data**, so a broken collection is never silent
- **A two-page dashboard**:
  - *Overview*: total size, change over 24 hours, number of tables and hypertables, size by table (pie chart and stacked graph), largest and fastest growing tables
  - *Hypertables*: compressed and uncompressed chunks (size, number, pie chart, by hypertable), uncompressed chunks by hypertable coloured green / yellow / red at 12 and 20 chunks, number of chunks by hypertable

Two exports are shipped with the same objects. They differ only in the dashboard:

| Export | Zabbix | Dashboard |
|---|---|---|
| [`7.0/`](./7.0/) | 7.0 to 7.4 | tables as a honeycomb, daily change as a bar graph |
| [`8.0/`](./8.0/) | 8.0 and newer | *Top items* lists with sparklines, sparklines in the value widgets |

## Requirements
- **Zabbix 7.0 or higher**: the `7.0/` export for Zabbix 7.0 to 7.4, the `8.0/` export for 8.0 and newer
- **Zabbix agent 2 with the PostgreSQL plugin** (packages `zabbix-agent2` and `zabbix-agent2-plugin-postgresql`) on a host that reaches the Zabbix database; the item `pgsql.custom.query` exists only in agent 2
- A PostgreSQL user that may read the Zabbix tables and, on TimescaleDB, the TimescaleDB catalog
- Two templates with the same items: `Zabbix DB tables size by Zabbix agent 2` (passive checks) and `Zabbix DB tables size by Zabbix agent 2 active` (active checks)

## Setup
### 1. Download the SQL query
The template runs one custom query; put it into a directory of its own on the host with the agent:
```bash
sudo mkdir -p /etc/zabbix/sql
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/Zabbix_DB_tables_size_by_Zabbix_agent_2/7.0/sql/zbxdb_tables.sql -O /etc/zabbix/sql/zbxdb_tables.sql
```

### 2. Enable custom queries in the agent
Download the drop-in file that points the PostgreSQL plugin to that directory:
```bash
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/Zabbix_DB_tables_size_by_Zabbix_agent_2/7.0/zbxdb_tables.conf -O /etc/zabbix/zabbix_agent2.d/plugins.d/zbxdb_tables.conf
```
It holds one line:
```text
Plugins.PostgreSQL.CustomQueriesPath=/etc/zabbix/sql/
```
Zabbix agent 2 8.0 and newer also need custom queries switched on, while agent 2 7.0 does not know that option and stops loading the PostgreSQL plugin when it is set. The plugin's own configuration lists the option only when the agent knows it, so this adds it only where it belongs:
```bash
grep -q CustomQueriesEnabled /etc/zabbix/zabbix_agent2.d/plugins.d/postgresql.conf && echo 'Plugins.PostgreSQL.CustomQueriesEnabled=true' | sudo tee -a /etc/zabbix/zabbix_agent2.d/plugins.d/zbxdb_tables.conf
```

### 3. Restart the agent
```bash
sudo systemctl restart zabbix-agent2
```

### 4. Test the query
Run the query as the agent will, with your database address, user, password and database name:
```bash
zabbix_agent2 -t 'pgsql.custom.query["tcp://localhost:5432","zbx_monitor","<password>","zabbix","zbxdb_tables"]'
```
A good answer is a JSON array with `tablename`, `size_bytes` and, on TimescaleDB, the chunk counts. `Key "pgsql.custom.query" is disabled.` means step 2 did not add `CustomQueriesEnabled` on an 8.0 agent; `Unknown metric pgsql.custom.query` means the PostgreSQL plugin is not loaded.

### 5. Import the template
Import the export for your Zabbix version (**Data collection -> Templates -> Import**):

| Zabbix | Passive checks | Active checks |
|---|---|---|
| 7.0 to 7.4 | [7.0](./7.0/template_zabbix_db_tables_size_by_zabbix_agent_2_7.0.yaml) | [7.0](./7.0/template_zabbix_db_tables_size_by_zabbix_agent_2_active_7.0.yaml) |
| 8.0 and newer | [8.0](./8.0/template_zabbix_db_tables_size_by_zabbix_agent_2_8.0.yaml) | [8.0](./8.0/template_zabbix_db_tables_size_by_zabbix_agent_2_active_8.0.yaml) |

Link one of them to the host with the agent and set `{$TABLES.PG.CONNSTRING}`, `{$TABLES.PG.USER}`, `{$TABLES.PG.PASSWORD}` and `{$TABLES.PG.DATABASE}` on it (table below).

### 6. Check the result
The query runs every 15 minutes. **Monitoring -> Latest data**, tag `component: tables`, then shows the total size and the number of tables, the discovered tables appear after the second run, and the host has the dashboard *Zabbix DB tables size*. The change over 24 hours counts from the first value until a day of history exists.

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$TABLES.PG.CONNSTRING}` | `tcp://localhost:5432` | Set for your environment | PostgreSQL connection URI or named Zabbix Agent 2 session used by the table-size checks. Match an available database endpoint or agent session configuration. |
| `{$TABLES.PG.DATABASE}` | `zabbix` | Set for your environment | PostgreSQL database queried for table and hypertable sizes. Set the database name for the monitored instance. |
| `{$TABLES.PG.PASSWORD}` | *(empty, secret text)* | Set a secret on the host | Password for the PostgreSQL monitoring account. Configure a host secret when password authentication is required; an empty value may be used with the authentication method configured for the named agent session. |
| `{$TABLES.PG.USER}` | *(empty)* | Set for your environment | PostgreSQL monitoring username passed to the agent PostgreSQL checks. Grant the account the access required to read the table-size and catalog data queried by the export. |
| `{$TABLES.SIZE}` | `10` | Optional override | Size in megabytes above which a table is discovered on its own; smaller tables are summed into `other`. This is a discovery filter rather than an alarm threshold. |
| `{$TABLES.SPLIT.COMPRESSION}` | `true` | Optional override | `true` collects the size of the compressed and of the uncompressed chunks of every hypertable as two more items, which the dashboard graph "Size of chunks by hypertable" shows. Any other value leaves them out; the total size of every table and the chunk counts are always collected. |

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
