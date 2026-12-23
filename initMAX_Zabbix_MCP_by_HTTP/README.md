<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>initMAX Zabbix MCP by HTTP</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Availability, API health and usage of the initMAX Zabbix MCP Server</strong></p>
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

Use this template to check whether clients can reach the [initMAX Zabbix MCP Server](https://github.com/initMAX/zabbix-mcp-server)
and run a tool. Zabbix polls the service directly. The host needs no agent or interface.

For traces, logs and 95th percentile latency, use **initMAX Zabbix MCP by OTLP** with
[Zabbix 8.0 APM](https://www.initmax.com/wiki/zabbix-8-0-apm-setup/). You can link both templates
to one host. To avoid duplicate usage and settings alerts, disable **Get metrics** and
**Failed tool calls, in %** in the HTTP template when OTLP covers those checks.

## What is monitored

| Check | What it tells you |
|---|---|
| Service | An anonymous request to `/health` checks availability. A second request with the MCP token reports uptime, version and the health of the Zabbix servers visible to that token. |
| Zabbix servers | Discovery tracks API response time, version, credential errors, token expiry when available and the age of the last health check. |
| MCP session | Every five minutes Zabbix opens a session, lists tools and calls `host_get` for one host ID. This call appears in the monitoring token's usage. |
| Optional endpoints | Checks the admin portal and public `/health` endpoints, plus OAuth metadata and issuer. |
| Releases | Compares the running version with the latest GitHub release. A difference can also mean you run a development build. |
| Usage and settings | With `/metrics`, discovers clients, tools, API requests, token expiry dates and settings. Tracks call rates, failures, average duration, rejected requests, rate limits, sessions and telemetry delivery. |

The **Zabbix MCP** dashboard has **Overview**, **Usage** and **Settings** pages.
Triggers cover availability, authentication, latency, failures, token expiry, restarts,
changes to versions and settings, and telemetry delivery failures.

## Requirements

- Zabbix **7.0**, **7.4** or **8.0**. The server or proxy monitoring the host must reach the
  MCP server over Streamable HTTP. Use HTTPS with a trusted certificate for remote connections.
- Zabbix MCP Server **1.45+** for detailed health checks and **1.51+** for usage and settings.
  Without `/metrics`, disable **Get metrics** and **Failed tool calls, in %**.
- Optional checks need access to the configured endpoints. Disable **Latest release** if
  the monitoring server or proxy cannot reach `api.github.com`.

## Setup

### 1. Create a monitoring token

In the MCP admin portal, open **Tokens → Create**. Create a dedicated **read-only** MCP token
with only the **monitoring** scope. Restrict **Allowed IPs** to the monitoring server or proxy.
Copy the token when the portal displays it. A Zabbix API token will not work here.

For usage and settings, an admin must also enable **Allow reading /metrics**. This grants
visibility into **all callers**, including token names and clients excluded from OTLP metrics.
See the [MCP metrics configuration](https://github.com/initMAX/zabbix-mcp-server/blob/v1.51/docs/TELEMETRY.md#get-metrics)
for file-based setup and permissions.

### 2. Import the template

In **Data collection → Templates → Import**, select the export for your Zabbix version.

- [Zabbix 8.0](./8.0/template_initmax_zabbix_mcp_by_http_8.0.yaml)
- [Zabbix 7.4](./7.4/template_initmax_zabbix_mcp_by_http_7.4.yaml)
- [Zabbix 7.0](./7.0/template_initmax_zabbix_mcp_by_http_7.0.yaml)

### 3. Configure the host

In **Data collection → Hosts**, create a host without interfaces and link **initMAX Zabbix MCP by HTTP**.
On 7.4 and 8.0 you can also search for **Zabbix MCP** in the **Host Wizard**.
Set **Monitored by** to the server or proxy allowed by the token.

| Host macro | Value |
|---|---|
| `{$ZABBIX.MCP.URL}` | Base URL such as `https://mcp.example.com:8080`, without `/mcp` or a trailing slash |
| `{$ZABBIX.MCP.TOKEN}` | Monitoring token from step 1, stored as **Secret text** |
| `{$ZABBIX.MCP.CHECK.TLS.VERIFY}` | Set to `1` for remote connections. The default is `0`. |
| `{$ZABBIX.MCP.PORTAL.URL}` | Optional admin portal base URL, e.g. `https://mcp.example.com:9090` |
| `{$ZABBIX.MCP.PUBLIC.URL}` | Optional public base URL, e.g. `https://mcp.example.com` |
| `{$ZABBIX.MCP.OAUTH.URL}` | Optional OAuth issuer base URL, e.g. `https://mcp.example.com` |

**TLS verification.** The HTTP agent items, including `/health` and `/metrics`, always verify
HTTPS certificates. The scripted `/mcp` check has its own switch. With the default `0`, it
can send the token to a server with an untrusted certificate. Use this mode only on a trusted path.

Enable **Verify TLS for the MCP check** in the Host Wizard or set `{$ZABBIX.MCP.CHECK.TLS.VERIFY}`
to `1`. Use a direct HTTPS URL with a matching hostname. For a private CA, install its certificate
in the system trust store of the Zabbix server or proxy running the check. Script verification
requires Zabbix [7.0.28](https://github.com/zabbix/zabbix/blob/7.0.28/src/libs/zbxembed/httprequest.c)
or later in the 7.0 branch, [7.4.12](https://github.com/zabbix/zabbix/blob/7.4.12/src/libs/zbxembed/httprequest.c)
or later in the 7.4 branch, or 8.0. If the runtime ignores the TLS options, the strict check
stops before sending the token.

### 4. Verify the checks

Open **Monitoring → Latest data** for the host. Check **Service status** and
**Zabbix servers: Overall health** first. **MCP check: Status** should show **Up**
after the first five-minute check. Run **Execute now** on **Endpoint discovery**
and **OAuth discovery** to check optional URLs immediately.

| Symptom | What to check |
|---|---|
| Service is up but health details are missing | Check the MCP token, allowed source IP and whether the reverse proxy forwards the Authorization header. |
| Only the scripted check works over HTTPS | Check the certificate chain and hostname. The script skips verification unless you enable it. |
| MCP check fails | Read **MCP check: Last error**. Check the URL, token scope, access to `host_get` and the selected Zabbix server. |
| No usage data | Check **Get metrics**. HTTP 403 can indicate missing permission. HTTP 404 can mean an older server or no token with metrics access. |
| A tool or client is missing | Make a tool call and check the discovery filters. Rates require at least two counter samples. |

Clients and tools remain visible while the server exports their counters. The seven-day
retention period starts when discovery stops finding them, even if the last call was much earlier.

### Macros used
| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$ZABBIX.MCP.API.RESPONSE_TIME.MAX.WARN}` | `3` | Optional override | API response time limit in seconds over five minutes. |
| `{$ZABBIX.MCP.API.TOKEN.EXPIRY.WARN}` | `14` | Optional override | Days before Zabbix API token expiry to raise a warning. |
| `{$ZABBIX.MCP.AUTH.REFUSED.MAX.WARN}` | `5` | Optional override | Warn when rejected requests per minute exceed this limit for ten minutes. |
| `{$ZABBIX.MCP.CALLS.FAILED.MIN.COUNT}` | `20` | Optional override | Minimum estimated calls in ten minutes for the failure alert. |
| `{$ZABBIX.MCP.CALLS.FAILED.PCT.MAX.WARN}` | `50` | Optional override | Warn when the failure percentage exceeds this limit for ten minutes and traffic reaches the minimum call count. |
| `{$ZABBIX.MCP.CHECK.RESPONSE_TIME.MAX.WARN}` | `5` | Optional override | Time limit in seconds for the test tool call over a 15-minute window. |
| `{$ZABBIX.MCP.CHECK.TLS.VERIFY}` | `0` | Optional override | Set to `1` to require HTTPS and verify the certificate chain and hostname for the scripted MCP session. |
| `{$ZABBIX.MCP.CLIENT.NAME.MATCHES}` | `.*` | Optional filter | Regular expression to include matching MCP token names and OAuth client IDs. |
| `{$ZABBIX.MCP.CLIENT.NAME.NOT_MATCHES}` | `CHANGE_IF_NEEDED` | Optional filter | Regular expression to exclude matching MCP token names and OAuth client IDs. |
| `{$ZABBIX.MCP.HEALTH.CHECK.AGE.MAX.WARN}` | `300` | Optional override | Maximum age of a backend health check in seconds. Keep above the MCP health check interval. |
| `{$ZABBIX.MCP.HTTP.PROXY}` | empty | Optional | Optional HTTP proxy for requests to the MCP endpoints and GitHub. |
| `{$ZABBIX.MCP.OAUTH.URL}` | empty | Optional, set on the host | OAuth issuer base URL. Leave empty to skip OAuth discovery. |
| `{$ZABBIX.MCP.PORTAL.URL}` | empty | Optional, set on the host | Admin portal base URL. Leave empty to skip the portal check. |
| `{$ZABBIX.MCP.PUBLIC.URL}` | empty | Optional, set on the host | Client-facing base URL. Leave empty to skip the public endpoint check. |
| `{$ZABBIX.MCP.RELEASE.URL}` | `https://api.github.com/repos/initMAX/zabbix-mcp-server/releases/latest` | Optional override | GitHub API endpoint for the latest release. |
| `{$ZABBIX.MCP.SERVER.FAILED.PCT.MAX.WARN}` | `50` | Optional override | Warn when the failed API request percentage for a server exceeds this limit for ten minutes. |
| `{$ZABBIX.MCP.SERVER.NAME.MATCHES}` | `.*` | Optional filter | Regular expression to include matching Zabbix server names. |
| `{$ZABBIX.MCP.SERVER.NAME.NOT_MATCHES}` | `CHANGE_IF_NEEDED` | Optional filter | Regular expression to exclude matching Zabbix server names. |
| `{$ZABBIX.MCP.SETTING.NAME.MATCHES}` | `.*` | Optional filter | Regular expression to include matching setting owners, including `MCP server`. |
| `{$ZABBIX.MCP.SETTING.NAME.NOT_MATCHES}` | `CHANGE_IF_NEEDED` | Optional filter | Regular expression to exclude matching setting owners, including `MCP server`. |
| `{$ZABBIX.MCP.TIMEOUT}` | `10s` | Optional override | Timeout per HTTP request. For the scripted MCP check this covers the whole session. |
| `{$ZABBIX.MCP.TOKEN}` | empty, Secret text | Required, set on the host | Dedicated read-only MCP token from step 1. |
| `{$ZABBIX.MCP.TOKEN.EXPIRY.WARN}` | `14` | Optional override | Days before MCP token expiry to raise a warning. |
| `{$ZABBIX.MCP.TOKEN.NAME.MATCHES}` | `.*` | Optional filter | Regular expression to include matching token names for expiry checks. |
| `{$ZABBIX.MCP.TOKEN.NAME.NOT_MATCHES}` | `CHANGE_IF_NEEDED` | Optional filter | Regular expression to exclude matching token names for expiry checks. |
| `{$ZABBIX.MCP.TOOL.DURATION.MAX.WARN}` | `10` | Optional override | Average tool duration limit in seconds over ten minutes. Use a macro context to override it per tool. |
| `{$ZABBIX.MCP.TOOL.DURATION.MAX.WARN:"report_generate"}` | `60` | Optional override | Duration limit in seconds for PDF generation. |
| `{$ZABBIX.MCP.TOOL.NAME.MATCHES}` | `.*` | Optional filter | Regular expression to include matching tool names. |
| `{$ZABBIX.MCP.TOOL.NAME.NOT_MATCHES}` | `CHANGE_IF_NEEDED` | Optional filter | Regular expression to exclude matching tool names. |
| `{$ZABBIX.MCP.URL}` | `http://localhost:8080` | Required, set on the host | MCP base URL including scheme and port. Omit the trailing slash and `/mcp`. |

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
