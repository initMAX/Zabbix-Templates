<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix Media HTML Template</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Clean, structured HTML notifications for Problem, Recovery and Update</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#key-features"><strong>Key features</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#setup"><strong>Setup</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->
<img src="./.readme/screen/problem.png" width="32%" alt="Problem notification">
    <img src="./.readme/screen/update.png" width="32%" alt="Update notification">
    <img src="./.readme/screen/recovery.png" width="32%" alt="Recovery notification">
<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
This media type provides a reusable HTML notification layout for Zabbix. The message bodies are separated
into individual files (Problem, Recovery, Update) for easy editing and versioning.

**Package version:** 7.0-1

## Key features
- **Severity-aware colors** on headers and bars to make priority instantly visible.
- **Outlook-safe table layout** with consistent spacing and full-width action buttons.
- **Light/dark mode aware** layout with automatic logo swap and contrast-safe colors.
- **Smart action buttons** with direct links to event, problems view, host inventory, and host graphs.
- **Latest data detection**: shows graph vs. values based on item value type and hides when trigger uses multiple items.
- **Optional fields** (e.g., trigger description) render only when available to keep emails clean.
- **Multi-item triggers** are detected to avoid misleading single-item shortcuts.

## Requirements
- **Zabbix 7.0.4 or higher** (required macro functions)

## Setup
1. If not already set, define global macro `{$ZABBIX.URL}` with your Zabbix frontend URL.  
   The value is used as the base URL for links to the Zabbix frontend and is set in **Administration → General → Macros**.
2. Import the media type from [`initmax_custom_html_email_mediatype.yaml`](./7.0/initmax_custom_html_email_mediatype.yaml).
3. Configure the SMTP server and sender settings for your environment.
4. Ensure your action uses **HTML** message format and test notifications.

## Structure
- `7.0/initmax_custom_html_email_mediatype.yaml` - Zabbix media type export
- `html/problem.html` - HTML for Problem notifications
- `html/recovery.html` - HTML for Recovery notifications
- `html/update.html` - HTML for Update notifications

Raw HTML content is stored in the `html/` directory as a reference only (templates already include it).

## Used macros
| Macro | Type | Purpose |
|-------|------|---------|
| `{$ZABBIX.URL}` | Global | Base URL for links to the Zabbix frontend (example: https://www.initmax.com/zabbix) |
| `{EVENT.NAME}` | Built-in | Problem name (Problem/Update) |
| `{EVENT.TIME}` | Built-in | Problem time (Problem) |
| `{EVENT.DATE}` | Built-in | Problem date (Problem) |
| `{EVENT.SEVERITY}` | Built-in | Severity name (Problem) |
| `{EVENT.ID}` | Built-in | Event ID (Problem/Update) |
| `{EVENT.OPDATA}` | Built-in | Operational data (Problem) |
| `{EVENT.TAGS}` | Built-in | Event tags (Problem/Update) |
| `{EVENT.STATUS}` | Built-in | Problem status (Update) |
| `{EVENT.ACK.STATUS}` | Built-in | Acknowledged status (Update) |
| `{EVENT.UPDATE.TIME}` | Built-in | Update time (Update) |
| `{EVENT.UPDATE.DATE}` | Built-in | Update date (Update) |
| `{EVENT.UPDATE.ACTION}` | Built-in | Update action (Update) |
| `{EVENT.UPDATE.MESSAGE}` | Built-in | Update message (Update) |
| `{EVENT.RECOVERY.NAME}` | Built-in | Recovery event name (Recovery) |
| `{EVENT.RECOVERY.TIME}` | Built-in | Recovery time (Recovery) |
| `{EVENT.RECOVERY.DATE}` | Built-in | Recovery date (Recovery) |
| `{EVENT.RECOVERY.ID}` | Built-in | Recovery event ID (Recovery) |
| `{EVENT.RECOVERY.TAGS}` | Built-in | Recovery tags (Recovery) |
| `{EVENT.RECOVERY.STATUS}` | Built-in | Recovery status text (Recovery) |
| `{EVENT.DURATION}` | Built-in | Problem duration (Recovery) |
| `{TRIGGER.ID}` | Built-in | Trigger ID (links) |
| `{TRIGGER.DESCRIPTION}` | Built-in | Trigger description |
| `{TRIGGER.SEVERITY}` | Built-in | Trigger severity (Update bar) |
| `{HOST.ID}` | Built-in | Host ID (links) |
| `{HOST.NAME}` | Built-in | Host name |
| `{HOST.CONN}` | Built-in | Host connection info |
| `{USER.FULLNAME}` | Built-in | User full name (Update) |
| `{ITEM.ID1}` | Built-in | First item ID from trigger expression |
| `{ITEM.ID2}` | Built-in | Second item ID (used to hide single-item link) |
| `{ITEM.VALUETYPE}` | Built-in | Item value type (selects graph vs. values) |

Macro functions used in templates: `htmlencode()`, `urlencode()`, `regsub()`.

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
