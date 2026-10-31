<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Multiple Website certificate by Zabbix agent 2</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong></strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#setup"><strong>Setup</strong></a> &nbsp;·&nbsp; <a href="#configuration"><strong>Configuration</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->
<img src="./.readme/screen/MultipleWebsiteCerts.png" width="880">
<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
This template monitors TLS/SSL certificates across multiple websites simultaneously. Based on the original Zabbix template "Website certificate by Zabbix agent 2", it provides two deployment options:

1. Item Discovery Mode (Default): Template automatically creates items to monitor all certificates on the host where the template is applied.
2. Host Discovery Mode: Optionally, you can activate discovery of virtual hosts, where a separate virtual host is created for each certificate.

Note: Switching between these modes is done in the template settings.

## Requirements
- Zabbix 7.0 or higher

## Setup
1. Download and import template (valid for the version)
   - Host Discovery Mode:
     - [7.0](./7.0/Multiple_Website_certificate_by_Zabbix_agent_2.yaml)
2. Assign on host

## Configuration
Set {$CERT.ARRAY} macro with your certificate targets using format:
(<hostname1>:<port1>:<ip1>),(<hostname2>:<port2>:<ip2>),(<hostname3>)

- Hostname: Required, FQDN of the website (e.g., example.com)
- Port: Optional, defaults to {$CERT.DEFAULT.PORT} (443) if omitted
- IP: Optional, allows checking certificates on specific IP addresses

## Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$CERT.ARRAY}` | `(<hostname1>:<port1>:<ip1>),(<hostname2>:<port2>:<ip2>)` | Set for your environment | Comma-separated list of certificate targets in (hostname:port:IP) groups. Configure this list on the parent host; discovery creates the per-target hosts. |
| `{$CERT.DEFAULT.PORT}` | `443` | Optional override | Default port if not specified in CERT.ARRAY entries. |
| `{$CERT.EXPIRY.HIGH}` | `7` | Optional override | Critical threshold: Number of days until the certificate expires. |
| `{$CERT.EXPIRY.WARN}` | `30` | Optional override | Warning threshold: Number of days until the certificate expires. |
| `{$CERT.WEBSITE.HOSTNAME}` | *(empty)* | Discovery / target host | Website DNS name used for the TLS connection on a discovered or manually configured certificate host. Discovery supplies the target-specific value through its host prototype. |
| `{$CERT.WEBSITE.IP}` | *(empty)* | Discovery / target host | Optional destination IP for the certificate connection; discovery supplies the target-specific value. Keep empty to resolve the hostname when supported by the certificate check. |
| `{$CERT.WEBSITE.PORT}` | `443` | Discovery / target host | TLS port used on the target certificate host. Discovery supplies the target-specific value from the target list or default port. |

<!-- INITMAX MACROS:END -->

## Collected Metrics
- Certificate issuer
- Certificate subject
- Certificate validity period
- Days until certificate expiration
- Certificate validation status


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
