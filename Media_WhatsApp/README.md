<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>WhatsApp Notifications for Zabbix</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Integrates Zabbix notifications with WhatsApp Cloud API using webhook and predefined message templates.</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#installation"><strong>Installation</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->

## Description
This template integrates WhatsApp notifications with Zabbix, leveraging WhatsApp Cloud API via webhook and predefined message templates for efficient and structured alerting.

## Requirements
- **Zabbix 7.0 or higher**
- WhatsApp Cloud API (Meta Developer account required)
- Valid access token and phone number ID configured in Zabbix

## Installation

Please follow our detailed guide for step-by-step instructions:

- [🇬🇧 English version](https://www.initmax.com/wiki/zabbix-and-whatsapp-notification-integration/)
- [🇨🇿 Česká verze](https://www.initmax.cz/wiki/zabbix-a-whatsapp-integrace-notifikaci/)

<a id="macros-used"></a>

### Media type parameters

These are webhook parameters, not host user macros. Configure the credentials on the media type and let the action supply event and recipient values.

<!-- INITMAX MEDIA PARAMS:BEGIN -->

| Parameter | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `access_token` | *(token placeholder)* | Set on media type | WhatsApp Cloud API access token used for request authorization. |
| `event_date` | `{EVENT.DATE}` | From action | Event date used in the WhatsApp message body. |
| `event_id` | `{EVENT.ID}` | From action | Event identifier placed in the message body. |
| `event_name` | `{EVENT.NAME}` | From action | Event name placed in the body and URL-encoded for the first URL-button parameter. |
| `event_severity` | `{EVENT.SEVERITY}` | From action | Event severity placed in the message body. |
| `event_status` | `{EVENT.STATUS}` | From action | Event status placed in the message header. |
| `event_time` | `{EVENT.TIME}` | From action | Event time used in the message body. |
| `host_name` | `{HOST.NAME}` | From action | Host name placed in the message body. |
| `item_id` | `{ITEM.ID}` | From action | Item identifier URL-encoded for the second URL-button parameter. Verify that the action context expands this macro. |
| `item_lastvalue` | `{{ITEM.LASTVALUE}.regsub("^(.{0,500}).*$", "\1…")}` | From action | Item last value placed in the message body. The shipped macro function shortens it to 500 characters and an ellipsis. |
| `meta_url` | `https://graph.facebook.com/v22.0/` | Optional API base | Meta Graph API base URL including the version and trailing slash. The webhook appends the phone-number ID and /messages; the shipped version is recorded here without implying future API availability. |
| `phone_number_id` | `<Phone number ID>` | Set on media type | Meta sender phone-number ID; this is the API resource identifier, not the visible telephone number. |
| `recipient` | `{ALERT.SENDTO}` | From user media | Destination supplied by Zabbix user media. The webhook strips non-digit characters before sending the number to WhatsApp. |

<!-- INITMAX MEDIA PARAMS:END -->

The webhook currently requests the `hello_world` WhatsApp message template with language `en_US`, a header, seven body values and two URL buttons. Your approved Meta message template must match that payload; changing access credentials alone does not adapt its structure. The detailed installation guides above explain the surrounding setup.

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
