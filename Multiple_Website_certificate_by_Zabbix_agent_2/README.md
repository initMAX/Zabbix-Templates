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
Monitors the TLS certificates of several websites from one host with Zabbix agent 2, based on the official template "Website certificate by Zabbix agent 2". The websites are listed in one macro, `{$CERT.ARRAY}`.

- **Item discovery** (default) - every certificate gets its items on the host the template is linked to: days to expiry, validity, issuer, subject, fingerprint, validation result.
- **Host discovery** (optional) - every certificate becomes a host of its own in the group `Certificates`, with the template `Multiple Website certificate by Zabbix agent 2 - Host monitoring`.
- **Triggers** - expired, expiring within `{$CERT.EXPIRY.HIGH}` and `{$CERT.EXPIRY.WARN}` days, invalid, fingerprint changed, and no data for 2 hours.

The dashboard *Multiple Certificate Items* has two pages. **Overview** shows how many certificates are watched, the certificates sorted by the days left, the used part of their lifespan and their validation result, the certificate problems and a graph of the days left. **Certificates** is a navigator grouped by certificate, with the card, the last value and the graph of the selected item. The 7.0 export shows the per-certificate values in one *Data overview* table and has no item card.

## Requirements
- **Zabbix 7.0 or higher**: the `7.0/` export for Zabbix 7.0 to 7.4, the `8.0/` export for 8.0 and newer
- **Zabbix agent 2** on the host that checks the certificates (item `web.certificate.get`); the classic agent does not have it
- The websites reachable from that host on their TLS port

## Setup
### 1. Check that the agent reads a certificate
On the host with Zabbix agent 2, ask for one of the websites:
```bash
zabbix_agent2 -t 'web.certificate.get[www.example.com,443]'
```
A good answer is JSON with `"x509"` and `"result"`. `Connection refused` or a timeout means the site is not reachable from this host.

### 2. Import the template
Two variants exist: `Multiple Website certificate by Zabbix agent 2` collects with passive checks (the host needs a Zabbix agent interface), `Multiple Website certificate by Zabbix agent 2 active` with active checks (the agent needs `ServerActive`, and `Hostname` equal to the host name in Zabbix). Import the one that matches the agent (**Data collection -> Templates -> Import**):

| Zabbix | Passive checks | Active checks |
|---|---|---|
| 7.0 to 7.4 | [7.0](./7.0/template_multiple_website_certificate_by_zabbix_agent_2_7.0.yaml) | [7.0](./7.0/template_multiple_website_certificate_by_zabbix_agent_2_active_7.0.yaml) |
| 8.0 and newer | [8.0](./8.0/template_multiple_website_certificate_by_zabbix_agent_2_8.0.yaml) | [8.0](./8.0/template_multiple_website_certificate_by_zabbix_agent_2_active_8.0.yaml) |

One file holds both templates and creates the host group `Certificates`.

### 3. List the websites and link the template
Link `Multiple Website certificate by Zabbix agent 2` (or its `active` variant) to the host with the agent and set `{$CERT.ARRAY}` on it, one group per website: `(hostname:port:ip)`, port and IP optional.
```text
(www.example.com),(mail.example.com:993),(intranet.example.com:443:10.0.0.15)
```
A missing port is `{$CERT.DEFAULT.PORT}` (443); the IP connects to that address instead of the one DNS returns.

### 4. Optional: one host per certificate
On the host, open **Data collection -> Hosts -> *host* -> Discovery**, enable **Multiple cert host discovery** and disable **Multiple cert item discovery**. The next discovery creates the hosts `cert_<name>_<port>` in the group `Certificates`.

The discovered hosts take over the interfaces of this host and read the certificate with a passive check. Host discovery therefore needs a Zabbix agent interface on this host, also with the `active` variant.

### 5. Check the result
Within 15 minutes **Monitoring -> Latest data** of the host shows `Cert <name>_<port>: Days to expire` for every website, and the host has the dashboard *Multiple Certificate Items*. Use **Execute now** on *List of monitored certificates* to start the discovery at once.

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$CERT.ARRAY}` | `(<hostname1>:<port1>:<ip1>),(<hostname2>:<port2>:<ip2>)` | Set for your environment | Comma-separated list of certificate targets in (hostname:port:IP) groups. Configure this list on the parent host; discovery creates the items or the per-target hosts. |
| `{$CERT.DEFAULT.PORT}` | `443` | Optional override | Default port if not specified in CERT.ARRAY entries. |
| `{$CERT.EXPIRY.HIGH}` | `7` | Optional override | High severity threshold: days left until the certificate expires. |
| `{$CERT.EXPIRY.WARN}` | `30` | Optional override | Warning threshold: days left until the certificate expires. |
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
