<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix SMSEagle Media Type</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>SMS &amp; voice-call notifications via SMSEagle with two-way ACK</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#two-way-ack-acknowledge-by-sms"><strong>Two-way ACK (acknowledge by SMS)</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#setup"><strong>Setup</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
SMSEagle notification media types for Zabbix - send alerts as **SMS** or as a **voice call**
(text-to-speech) through an [SMSEagle](https://www.smseagle.eu) hardware SMS gateway via its REST
API v2. Agentless webhook, no external scripts.

This package contains two media types:
- **SMSEagle SMS** - SMS notifications (`type=sms`).
- **SMSEagle Voice** - voice call with advanced TTS (`type=tts_adv`). Set `type` to `tts_adv,sms`
  to also send an accompanying ACK-instruction SMS together with the call.

## Two-way ACK (acknowledge by SMS)
> [!NOTE]
> Inbound acknowledge requires **SMSEagle firmware 6.31 or newer** (released 2026-06-01), which
> added the native `POST (Zabbix ACK)` webhook method ("Webhooks: added integration for Zabbix API
> ACK"). On older firmware the outgoing ACK instruction in the alert messages still works, but the
> reply is not processed automatically.

The problem message contains: `For ACK please respond with message: ACK {EVENT.ID} <message>`.
A recipient replies with `ACK eventid <message>` - the event ID is mandatory, the `<message>` is
optional (Zabbix `<...>` notation) - and the problem is acknowledged in Zabbix.

Inbound handling is done natively by SMSEagle - no custom receiver needed. In the SMSEagle UI under
**Webhooks**, add a rule with:
- **URL method**: `POST (Zabbix ACK)`
- **URL**: the full path to your Zabbix API endpoint `api_jsonrpc.php`, e.g.
  `https://zabbix.example.com/api_jsonrpc.php` (or `https://zabbix.example.com/zabbix/api_jsonrpc.php`
  if Zabbix runs under a `/zabbix` sub-path)
- **API key of your service**: a Zabbix API token belonging to a user allowed to acknowledge problems
- **Send request when**: Always send, **Send request for**: Incoming message

## Requirements
- **Zabbix 7.0 or higher**
- SMSEagle device with REST API v2 and an API access token
- Network access from the Zabbix server/proxy to the SMSEagle device

## Setup
### 1. Create an SMSEagle API access token
In the SMSEagle web UI open **Users**, pick (or create) a dedicated user and click
**Access to API**:
1. Select **APIv2**.
2. Click **Generate new token** and copy the value.
3. Under **Manage allowed API methods** enable only what is needed (least privilege):
   - **Messages -> Send SMS** (`POST`) - required for the SMS media type
   - **Calls -> Make a TTS Advanced call** (`POST`) - required for the Voice media type
   - if you use the `tts_adv,sms` switch on the Voice media type, enable **both** of the above
4. **Save**.

This token goes into the `access_token` parameter of the media type. It is a different token from
the Zabbix API token used for the two-way ACK above.

### 2. Find the voice ID (Voice media type only)
`voice_id` is device-specific - it depends on the TTS voices installed on your SMSEagle. In the UI
go to **Calls -> TTS Voice models** and use the number from the **ID** column for the desired
language/voice (online voices are under **Calls -> TTS Online voice models**). Example IDs differ
per device, e.g. `4` = Czech, `1` = German, `2`/`3` = English.

### 3. Import and configure the media types
1. Import [`mediatype-SMSEagle-by-initMAX.yaml`](./7.0/mediatype-SMSEagle-by-initMAX.yaml) into
   **Alerts -> Media types**.
2. On each media type set:
   - `url` - your SMSEagle URL (e.g. `https://10.10.0.100`)
   - `access_token` - the token from step 1
   - `http_proxy` - optional, leave empty unless the webhook must go through an HTTP proxy
   - (Voice) `voice_id` - the ID from step 2
3. Assign the media type to users (**Users -> Users -> Media**). The recipient (`{ALERT.SENDTO}`)
   accepts: a phone number, `<id>:c` for a Phonebook contact, or `<id>:g` for a Phonebook group
   (comma-separated for multiple).
4. Use the media type in your **Trigger actions**.

<!-- INITMAX MEDIA PARAMS:BEGIN -->

| Parameter | SMS export default | Voice export default | Configuration | Meaning and effect |
|---|---|---|---|---|
| `access_token` | *(token placeholder)* | *(token placeholder)* | Set on media type | SMSEagle API v2 token; replace the placeholder with a token permitted to send the selected notification channel. |
| `encoding` | `standard` | `standard` | SMS | SMS text encoding: standard or unicode. It is not a voice-language selector. |
| `flash` | `false` | `false` | SMS | true requests a flash SMS; false is the normal SMS behaviour. This does not configure a voice call. |
| `http_proxy` | *(empty)* | *(empty)* | Optional | HTTP proxy URL. Empty means a direct request without a proxy. |
| `modem_no` | `default` | `default` | Optional | Select a sending modem by its number on a multi-modem device. The sentinel default is omitted from the request so the gateway chooses. |
| `oid` | `default` | `default` | SMS, optional | Caller-defined message/recipient correlation identifier. The sentinel default is omitted; it is not a recipient number. |
| `priority` | `0` | `0` | Optional | Queue priority. Higher values are processed ahead of lower-priority entries; the default 0 is omitted by the webhook. |
| `recipient` | `{ALERT.SENDTO}` | `{ALERT.SENDTO}` | From user media | Recipient supplied by Zabbix. Accepts a number, <id>:c for a Phonebook contact or <id>:g for a group; use comma-separated recipients. |
| `test` | `false` | `false` | SMS simulation | true simulates SMS submission without adding an outbox message; it does not prove delivery. The voice-call schemas do not define this flag. |
| `text` | `{ALERT.MESSAGE}` | `{ALERT.MESSAGE}` | From action | Message text supplied by Zabbix; voice media reads the text through the selected TTS voice. |
| `type` | `sms` | `tts_adv` | Per media type | sms selects SMS and tts_adv selects advanced TTS. Comma-separated channels send one request per channel. Legacy tts is also recognized; MMS requires an attachment payload that these alert parameters do not provide. |
| `url` | `<PLACE YOUR SMSEAGLE URL>` | `<PLACE YOUR SMSEAGLE URL>` | Set on media type | SMSEagle base URL, without /api/v2 or a trailing slash; the webhook appends the endpoint path. |
| `date` | Not exported | `YYYYmmDDHHMM` | Scheduling, optional | Scheduled send/call timestamp. The literal YYYYmmDDHHMM is an omission sentinel, not the accepted API date format. Use an ISO 8601 timestamp such as 2026-11-01T10:30:00+01:00 when scheduling. |
| `duration` | Not exported | `10` | Voice | Call duration, in seconds. The webhook sends the integer value to the selected call endpoint. |
| `send_after` | Not exported | `HH:MM` | SMS scheduling only | Earliest SMS sending time in HH:MM. The HH:MM placeholder is omitted. The voice API uses call_after instead; this webhook does not translate the parameter for calls. |
| `send_before` | Not exported | `HH:MM` | SMS scheduling only | Latest SMS sending time in HH:MM. The HH:MM placeholder is omitted. The voice API uses call_before instead; this webhook does not translate the parameter for calls. |
| `voice_id` | Not exported | `4` | Voice; set for device | Installed voice-model ID. The shipped sample 4 is device-specific; use the ID returned by your gateway. |

<!-- INITMAX MEDIA PARAMS:END -->

The defaults above are the media-type export values. Optional omission sentinels are removed by the webhook before the request is sent. Parameter applicability follows the [official API v2 contract](https://www.smseagle.eu/docs/apiv2/openapi.yaml); SMS-only fields do not enable corresponding voice features. A successful submission or simulation is not confirmation of delivery.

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
