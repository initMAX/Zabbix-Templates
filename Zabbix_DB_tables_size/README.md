<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix DB tables size</h1>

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

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#setup"><strong>Setup</strong></a> &nbsp;·&nbsp; <a href="#macro-reference"><strong>Macro reference</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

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
This template uses PostgreSQL Custom Query for monitoring Zabbix database tables size and growth. It discovers tables, differentiates between regular tables and TimescaleDB hypertables, and tracks their sizes. The template includes:

- **Automatic discovery of tables** controlled by the **{$TABLES.SIZE}** macro - only tables larger than this threshold (default: 10MB) will be discovered and monitored
- Support for both regular PostgreSQL tables and TimescaleDB hypertables
- **Optional compressed / uncompressed split** for hypertables controlled by the **{$TABLES.SPLIT.COMPRESSION}** macro - see the on-disk size of compressed chunks separately from uncompressed chunks
- **Chunk counts** for hypertables - total, compressed and uncompressed number of chunks
- **"Other" aggregate** - a discovered virtual `other` table summing the size of all tables at or below the **{$TABLES.SIZE}** threshold, so pie/honeycomb views add up to the full database size
- Dashboard with pie chart and graph visualizations of table sizes, including a stacked compressed vs uncompressed graph
- Dependent items for processing and filtering data
- Configurable PostgreSQL connection parameters

**SQL Query Path Configuration:**
```
Plugins.PostgreSQL.CustomQueriesEnabled=true
Plugins.PostgreSQL.CustomQueriesPath=/etc/zabbix/sql/
```

**Required SQL query file:** Place the `zbxdb_tables.sql` file in your SQL queries directory

**Key Macros:**
- **{$TABLES.SIZE}**: Defines the minimum size threshold (in MB) for table discovery. Only tables larger than this value will be included in monitoring. This allows you to focus on monitoring only the largest and most important tables, reducing unnecessary data collection.
- **{$TABLES.SPLIT.COMPRESSION}** (default: `false`): When set to `true`, each hypertable additionally gets two separate size items - `size (compressed)` and `size (uncompressed)` - so you can see the ratio between compressed and uncompressed chunks. The combined total `size` item is **always** kept as well, whether or not the split is enabled. Any other value collects only the combined size. Chunk-count items (total / compressed / uncompressed) are always collected for hypertables regardless of this macro. Regular (non-hypertable) tables are unaffected and always report a single combined size.

## Requirements
 - Zabbix 7.0 or higher

## Setup
1\. Download and import [template](./7.0/template_Zabbix_DB_tables_size.yaml)

2\. Create the SQL query directory if it doesn't exist (default: `/etc/zabbix/sql/`)

3\. Place the [`zbxdb_tables.sql`](./7.0/sql/zbxdb_tables.sql) file in the SQL queries directory

4\. Configure Zabbix Agent 2 with the correct PostgreSQL connection details in the host macros:
   - {$TABLES.PG.CONNSTRING}: Connection string (default: tcp://localhost:5432)
   - {$TABLES.PG.USER}: PostgreSQL username with read access to table metadata
   - {$TABLES.PG.PASSWORD}: Password for the PostgreSQL user
   - {$TABLES.PG.DATABASE}: Database name (default: zabbix)
   - **{$TABLES.SIZE}**: Minimum size threshold in MB for table discovery (default: 10) - **only tables larger than this value will be discovered and monitored**
   - **{$TABLES.SPLIT.COMPRESSION}**: Set to `true` to additionally collect separate compressed / uncompressed chunk size items for hypertables; the combined total size is always kept (default: `false`)

5\. Assign the template to your Zabbix server or proxy host

## Macro reference

<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$TABLES.PG.CONNSTRING}` | `tcp://localhost:5432` | Set for your environment | PostgreSQL connection URI or named Zabbix Agent 2 session used by the table-size checks. Match an available database endpoint or agent session configuration. |
| `{$TABLES.PG.DATABASE}` | `zabbix` | Set for your environment | PostgreSQL database queried for table and hypertable sizes. Set the database name for the monitored instance. |
| `{$TABLES.PG.PASSWORD}` | *(empty)* | Set a secret on the host | Password for the PostgreSQL monitoring account. Configure a host secret when password authentication is required; an empty value may be used with the authentication method configured for the named agent session. |
| `{$TABLES.PG.USER}` | *(empty)* | Set for your environment | PostgreSQL monitoring username passed to the agent PostgreSQL checks. Grant the account the access required to read the table-size and catalog data queried by the export. |
| `{$TABLES.SIZE}` | `10` | Optional override | Minimum table size, in megabytes, for tables included by discovery. This is a discovery filter rather than an alarm threshold. |
| `{$TABLES.SPLIT.COMPRESSION}` | `false` | Optional override | Set to "true" to additionally collect separate compressed / uncompressed chunk size items for hypertables. The combined total size item is always kept. Any other value collects only the combined size (default). |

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
