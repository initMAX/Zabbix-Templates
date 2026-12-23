<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>initMAX Zabbix MCP by OTLP</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Tool usage, latency and errors from initMAX Zabbix MCP Server telemetry</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#what-is-monitored"><strong>What is monitored</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#setup"><strong>Setup</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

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

Use this template to monitor the [initMAX Zabbix MCP Server](https://github.com/initMAX/zabbix-mcp-server)
from its OpenTelemetry metrics, traces and logs. It queries data already stored in Zabbix APM.
Zabbix needs neither an MCP token nor network access to the MCP server.

For an active availability check, a test tool call, backend health, OAuth or release checks,
use **initMAX Zabbix MCP by HTTP**. Both templates can share a host. They overlap on usage,
settings and token expiry alerts.

## What is monitored

| Signal | What it tells you |
|---|---|
| Metrics | Whether telemetry is arriving, the MCP version, sessions, tool call rates, failures, average duration, rejected requests and rate limits. |
| Discovery | Calls and last activity by client, usage by tool, API requests and failures by Zabbix server, and expiry dates for tokens with a configured expiry. |
| Settings | Changes to switches, limits and choices, plus delivery status for each enabled telemetry signal. |
| Traces | The 95th percentile of tool call duration over five minutes by default. Inspect individual calls in **APM → Traces**. |
| Logs | Error and warning counts per query interval and the last error message. For errors within the same second, check the exact order in **APM → Logs**. |

The **Zabbix MCP telemetry** dashboard has **Overview** and **Settings** pages.
Triggers cover missing telemetry, failed or slow calls, refused tokens, API failures,
expiring tokens, log errors, delivery failures and changes to settings or versions.

## Requirements

- **Zabbix 8.0** with working APM ingestion and telemetry queries. For ClickHouse, the shared
  data source and the receiving proxy, follow the [initMAX APM setup guide](https://www.initmax.com/wiki/zabbix-8-0-apm-setup/).
- **Zabbix MCP Server 1.51+** with OpenTelemetry support. The Docker image includes it.
  For a Python installation, use the `zabbix-mcp-server[otel]` extra.
- Network access from the MCP server to the OTLP receiver. A direct connection to a Zabbix
  proxy uses gRPC on port **4317** by default.

## Setup

### 1. Enable telemetry on the MCP server

In **Settings → Telemetry**, enable **Send telemetry to a collector** and **Metrics**.
Enable **Traces** for percentiles and **Logs** for log items. For a direct connection,
select **gRPC** or **gRPC + TLS** to match the proxy and enter its address,
for example `zabbix-proxy.example.com:4317`. For mutual TLS, configure the CA,
client certificate and client key in the MCP server. The proxy address must match its certificate.
Keep the client key on the MCP server. The Zabbix host only needs the service name.

Give each MCP instance a unique **Service name**. The default is `zabbix-mcp-server`.
Instances sharing a name in the same data source contribute to the same queries.

For `config.toml`, certificates and per-client export controls, see the
[MCP telemetry documentation](https://github.com/initMAX/zabbix-mcp-server/blob/v1.51/docs/TELEMETRY.md#zabbix-80-as-the-receiver).

### 2. Import the template and link a host

Import the [Zabbix 8.0 export](./8.0/template_initmax_zabbix_mcp_by_otlp_8.0.yaml)
under **Data collection → Templates → Import**.

In **Data collection → Hosts**, use the **Host Wizard** or link **initMAX Zabbix MCP by OTLP**
to a host without interfaces. Set `{$ZABBIX.MCP.OTLP.SERVICE.NAME}` to the exact service name
from step 1. With the shared data source from the wiki, leave **Monitored by** set to
**Server**. The proxy receiving telemetry and the component querying it can be different.

### 3. Verify the data

In **Monitoring → Latest data**, filter by host. Within a few minutes,
**Telemetry: Series received** should be above zero and **Version** should show the MCP version.
Call a tool to populate client and tool discovery. Rates need at least two counter samples.

| Symptom | What to check |
|---|---|
| No series received | Compare the service name in **APM → Metrics** with the host macro. Check metric export and the MCP server log. |
| Telemetry query items are unsupported | Test the APM data source under **Administration → Data source** and check access from the component monitoring the host. |
| No percentile for a tool | Look for a sampled call in **APM → Traces** within the trace window. Check the trace switches for the service and client. |
| Zero log errors | Check **APM → Logs**. Disabled log export also produces zero counts. |
| A client is missing | Check its metrics export switch and the discovery filters. Metrics, traces and logs can be enabled separately. |

If the receiving proxy stops, recent samples stay visible for the metric window (three minutes
by default). **No telemetry received** fires after ten minutes of empty queries or 15 minutes
without query results. It clears when metrics return. Batches lost during the outage can leave
gaps in the history. The delivery status comes from the same telemetry stream and can retain
its last value during an outage.

Counter resets after an MCP restart can affect rates for up to `{$ZABBIX.MCP.OTLP.WINDOW}`.
The seven-day retention period for discovered items starts when their series disappear from
discovery. An idle tool can still be present in the exported counters.

### Macros used
| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$ZABBIX.MCP.OTLP.AUTH.REFUSED.MAX.WARN}` | `5` | Optional override | Warn when rejected requests per minute exceed this limit for ten minutes. |
| `{$ZABBIX.MCP.OTLP.CALLS.FAILED.MIN.COUNT}` | `20` | Optional override | Minimum estimated calls in ten minutes for the failure alert. |
| `{$ZABBIX.MCP.OTLP.CALLS.FAILED.PCT.MAX.WARN}` | `50` | Optional override | Warn when the failure percentage exceeds this limit for ten minutes and traffic reaches the minimum call count. |
| `{$ZABBIX.MCP.OTLP.CLIENT.NAME.MATCHES}` | `.*` | Optional filter | Regular expression to include matching MCP token names and OAuth client IDs. |
| `{$ZABBIX.MCP.OTLP.CLIENT.NAME.NOT_MATCHES}` | `CHANGE_IF_NEEDED` | Optional filter | Regular expression to exclude matching MCP token names and OAuth client IDs. |
| `{$ZABBIX.MCP.OTLP.INTERVAL}` | `1m` | Optional override | How often Zabbix queries telemetry. Log counts cover one interval. |
| `{$ZABBIX.MCP.OTLP.LOG.ERRORS.MAX.WARN}` | `5` | Optional override | Warn when the number of log errors in ten minutes exceeds this limit. |
| `{$ZABBIX.MCP.OTLP.SERVER.FAILED.PCT.MAX.WARN}` | `50` | Optional override | Warn when the failed API request percentage for a server exceeds this limit for ten minutes. |
| `{$ZABBIX.MCP.OTLP.SERVER.NAME.MATCHES}` | `.*` | Optional filter | Regular expression to include matching Zabbix server names. |
| `{$ZABBIX.MCP.OTLP.SERVER.NAME.NOT_MATCHES}` | `CHANGE_IF_NEEDED` | Optional filter | Regular expression to exclude matching Zabbix server names. |
| `{$ZABBIX.MCP.OTLP.SETTING.NAME.MATCHES}` | `.*` | Optional filter | Regular expression to include matching setting owners, including `MCP server`. |
| `{$ZABBIX.MCP.OTLP.SETTING.NAME.NOT_MATCHES}` | `CHANGE_IF_NEEDED` | Optional filter | Regular expression to exclude matching setting owners, including `MCP server`. |
| `{$ZABBIX.MCP.OTLP.SERVICE.NAME}` | `zabbix-mcp-server` | Override if different | Exact service name from **Settings → Telemetry**. Each instance needs its own name. |
| `{$ZABBIX.MCP.OTLP.TIME_SHIFT}` | `15s` | Optional override | Query delay to allow for delivery. Increase it if telemetry arrives late. |
| `{$ZABBIX.MCP.OTLP.TOKEN.EXPIRY.WARN}` | `14` | Optional override | Days before MCP token expiry to raise a warning. |
| `{$ZABBIX.MCP.OTLP.TOKEN.NAME.MATCHES}` | `.*` | Optional filter | Regular expression to include matching token names for expiry checks. |
| `{$ZABBIX.MCP.OTLP.TOKEN.NAME.NOT_MATCHES}` | `CHANGE_IF_NEEDED` | Optional filter | Regular expression to exclude matching token names for expiry checks. |
| `{$ZABBIX.MCP.OTLP.TOOL.DURATION.MAX.WARN}` | `10` | Optional override | Average tool duration limit in seconds over ten minutes. Use a macro context to override it per tool. |
| `{$ZABBIX.MCP.OTLP.TOOL.DURATION.MAX.WARN:"report_generate"}` | `60` | Optional override | Duration limit in seconds for PDF generation. |
| `{$ZABBIX.MCP.OTLP.TOOL.NAME.MATCHES}` | `.*` | Optional filter | Regular expression to include matching tool names. |
| `{$ZABBIX.MCP.OTLP.TOOL.NAME.NOT_MATCHES}` | `CHANGE_IF_NEEDED` | Optional filter | Regular expression to exclude matching tool names. |
| `{$ZABBIX.MCP.OTLP.TRACES.WINDOW}` | `5m` | Optional override | Time window for the 95th percentile of tool call duration. |
| `{$ZABBIX.MCP.OTLP.WINDOW}` | `3m` | Optional override | Aggregation window for counters and gauges. Keep it at least twice the metric export interval (1 minute by default). Short changes may be hidden by aggregation. |

<br>
<br>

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
