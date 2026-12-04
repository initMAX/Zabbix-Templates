<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Not Supported Items by Zabbix API</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Counts and lists the unsupported and no longer discovered items of a host.</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#setup"><strong>Setup</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->

## Description
Counts the unsupported items of a host and the items its discovery rules no longer find, and lists them with their errors on the host dashboard *Items health*.

- **Unsupported items** - number and share of the enabled items, counted by the Zabbix internal check `zabbix[host,,items_unsupported]`; it needs no API token
- **Items no longer discovered** - items waiting to be disabled or deleted by their discovery rule, read from the Zabbix API
- **Lists** of both, with the error of every unsupported item
- **Triggers** when either number is above its macro or rising, and when the API stops answering

The API is called once an hour per host, with the token in the `Authorization: Bearer` header. Zabbix 7.2 and newer read the token only from the header.

| Export | Zabbix | Notes |
|---|---|---|
| [`7.0/`](./7.0/template_not_supported_items_by_zabbix_api_7.0.yaml) | 7.0 to 7.4 | |
| [`8.0/`](./8.0/template_not_supported_items_by_zabbix_api_8.0.yaml) | 8.0 and newer | `selectDiscoveryData` instead of the deprecated `selectItemDiscovery`, sparklines on the dashboard |

## Requirements
- **Zabbix 7.0 or higher**: the `7.0/` export for Zabbix 7.0 to 7.4, the `8.0/` export for 8.0 and newer
- An API token of a user that may read the monitored hosts
- The Zabbix server or proxy that monitors the host can reach the Zabbix frontend over HTTP(S)

## Setup
### 1. Create a user and an API token
In **Users -> Users**, create a user whose role and user group may read the hosts you will link the template to; then in **Users -> API tokens** create a token for it and copy the token value.

### 2. Test the token from the Zabbix server or proxy
```bash
curl -s -X POST -H 'Content-Type: application/json-rpc' -H 'Authorization: Bearer <token>' -d '{"jsonrpc":"2.0","method":"host.get","params":{"output":["host"],"limit":1},"id":1}' https://<zabbix-frontend>/api_jsonrpc.php
```
A good answer has `"result":[{"host":...}]`. `Not authorized` means a wrong or expired token; an empty `result` means the user may read no host.

### 3. Import the template
Import the export for your Zabbix version from the table above (**Data collection -> Templates -> Import**).

### 4. Set the macros and link the template
Set `{$NS.API.URL}` to the frontend URL from step 2 without `/api_jsonrpc.php` and `{$NS.API.KEY}` to the token, on the template or on the hosts, and link the template to the hosts.

### 5. Check the result
The unsupported items are counted within 10 minutes; the API item runs once an hour, so use **Execute now** on *Get items from the Zabbix API* to see the lists at once. **Monitoring -> Latest data** of the host then shows the counts without an error, and the dashboard *Items health* lists the items.

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$NLD.ITEMS.COUNT}` | `10` | Optional override | Number of No Longer Discovered items tolerated before the count alarm fires; the trigger fires when the collected count is greater than this value. |
| `{$NS.API.KEY}` | *(empty, secret text)* | Set a secret on the host | Zabbix API token used to read the item states and discovery data, sent in the `Authorization: Bearer` header. Set a token whose user can read the monitored host and items; no token is included in the export. |
| `{$NS.API.URL}` | `https://<zabbix.dns>/zabbix` | Set for your environment | Base URL of the Zabbix frontend used by the monitoring script. Replace the hostname placeholder and preserve any frontend path required by your installation. |
| `{$NS.ITEMS.COUNT}` | `10` | Optional override | Number of unsupported items tolerated before the count alarm fires; the trigger fires when the collected count is greater than this value. |

<!-- INITMAX MACROS:END -->

***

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
