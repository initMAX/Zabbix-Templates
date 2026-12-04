<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix FreeIPA Client Template</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Native-first monitoring of FreeIPA client health and dependencies</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#monitoring-scope"><strong>Monitoring scope</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#setup"><strong>Setup</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
This template is designed for FreeIPA clients and focuses on native Zabbix keys wherever possible.
Zabbix Agent 2 **7.0+** is required. DNS response time and SRV checks use agent keys
`net.dns.perf` and `net.dns.record` (executed on the agent, not simple checks). Leaving the DNS
server parameter empty uses the local resolver. Resolver validation parses `/etc/resolv.conf` on
the client.
Exec-based checks are limited to FreeIPA-specific verification (Kerberos keytab test) and
timedatectl status for time sync. The goal is to provide comprehensive visibility into client
health and prevent silent outages (SSSD, DNS, time, packages).

## Monitoring scope
- Package inventory and version tracking (ipa-client, sssd, krb5, oddjob-mkhomedir)
- Service health (sssd, chronyd or systemd-timesyncd)
- Time sync status from timedatectl (NTP service enabled, clock synchronized, timezone)
- DNS resolver settings and validation of `/etc/resolv.conf` (expected IPA DNS like ipa01/ipa02)
- DNS response time (net.dns.perf to IPA DNS servers)
- DNS SRV checks for _kerberos and _ldap (net.dns.record) + per-DNS-server SRV response time/consistency
- Per-DNS-server A record check and response time for `{$IPA.DNS.TEST.NAME}` + consistency vs local resolver
- SSH login + home availability check (requires SSH agent check on Zabbix server/proxy)
- SRV target discovery (from _ldap._tcp), TCP connectivity checks, and DNS response time
- Kerberos keytab test (kinit -k)
- Certificate expiry checks
- SSSD log error patterns (requires active checks; consider narrowing regex or disabling on large fleets)

## Requirements
- **Zabbix 7.0 or higher**
- Zabbix **Agent 2 7.0+** installed on the IPA client (required)
- IPA client components installed (sssd, krb5, ipa-client)
- OpenSSL binary available on the client for CA expiration check
- Zabbix server/proxy must be able to reach the client over SSH for the SSH login check
- Optional extra SSH test requires a dedicated SSH account to verify login and home directory availability
- The SSH test expects a marker file `~/.ZABBIX` in the tested user's home (create it once; with mounted homes this is a one‑time setup)
- timedatectl available on the client (systemd-based systems)
- Active checks enabled if you use the SSSD log monitoring item (`logrt`)
- Optional sudo rule or ACL for the Kerberos keytab test

## Setup
### 1. Install IPA client packages
Install the IPA client and its dependencies using your distribution package manager.
Common packages include `ipa-client`, `sssd`, `krb5`/`krb5-workstation`, and `oddjob-mkhomedir`.

### 2. Download the agent config
```bash
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/FreeIPA_Client/7.0/freeipa_client.conf -O /etc/zabbix/zabbix_agent2.d/freeipa_client.conf
sudo chown zabbix:zabbix /etc/zabbix/zabbix_agent2.d/freeipa_client.conf
```

### 3. Allow Kerberos keytab access (required for the keytab test)
The keytab test uses `sudo` for `kinit`/`kdestroy` by default. Grant sudo rights as below.
If you prefer ACLs instead, remove `sudo` from the user parameter and grant read access to `/etc/krb5.keytab`.
```bash
cat <<'EOF' | sudo tee /etc/sudoers.d/zabbix-ipa-client >/dev/null
Defaults:zabbix !requiretty
zabbix ALL=(root) NOPASSWD: /usr/bin/kinit -k -t /etc/krb5.keytab *
zabbix ALL=(root) NOPASSWD: /usr/bin/kdestroy
EOF
sudo chmod 440 /etc/sudoers.d/zabbix-ipa-client
sudo visudo -cf /etc/sudoers.d/zabbix-ipa-client
```

### 4. Allow SSSD log access (optional)
If you want the `logrt` item to work, the `zabbix` user must be able to read `/var/log/sssd`.
The file mask uses a regex that matches only `.log` files (`^sssd_.*\.log$`) to avoid `.gz`.
Use ACLs to grant access and persist it for log rotation (default ACLs apply to directories only):
```bash
sudo setfacl -m u:zabbix:rx /var/log/sssd
sudo setfacl -m u:zabbix:r /var/log/sssd/sssd_*.log
sudo setfacl -d -m u:zabbix:rx /var/log/sssd
```

### 5. Restart agent
```bash
sudo systemctl restart zabbix-agent2
```

### 6. Test items
```bash
sudo -u zabbix zabbix_agent2 -t systemd.unit.get[sssd.service]
sudo -u zabbix zabbix_agent2 -t vfs.file.contents[/etc/resolv.conf]
sudo -u zabbix zabbix_agent2 -t net.dns.perf[,ipa01.example.com,A]
sudo -u zabbix zabbix_agent2 -t net.dns.record[,_kerberos._tcp.example.com,SRV]
sudo -u zabbix zabbix_agent2 -t ipa.kerberos.kinit[EXAMPLE.COM]
sudo -u zabbix zabbix_agent2 -t ipa.time.timedatectl
sudo -u zabbix zabbix_agent2 -t ipa.ca.notafter
```

### 6. Import template
Import [`template_freeipa_client_7.0.yaml`](./7.0/template_freeipa_client_7.0.yaml) and link it to the IPA client host.

Optionally tune macro thresholds (see below).

### Mandatory macros
The following macros must be set:
- `{$IPA.DNS.SERVERS.MATCH}`
- `{$IPA.DNS.SEARCH.MATCH}`
- `{$IPA.DNS.SRV.DOMAIN}`
- `{$IPA.DNS.TEST.NAME}`
- `{$IPA.PKG.VERSION.MATCH}`
- `{$IPA.KINIT.REALM}`
- `{$IPA.SSH.USER}`
- `{$IPA.SSH.PASS}`

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$IPA.DNS.SERVERS.MATCH}` | `IP_DNS_IPA1\|IP_DNS_IPA2` | Set for your environment | **MANDATORY.** Regex of expected DNS servers from `nameserver` lines in `/etc/resolv.conf` (full match; use IPs like `IP_DNS_IPA1\|IP_DNS_IPA2`) |
| `{$IPA.DNS.SEARCH.MATCH}` | `example.com` | Set for your environment | **MANDATORY.** Regex of expected search/domain from `/etc/resolv.conf` (what your clients should search) |
| `{$IPA.DNS.SRV.DOMAIN}` | `example.com` | Set for your environment | **MANDATORY.** Domain suffix used for SRV lookups, e.g. `_kerberos._tcp.<domain>` and `_ldap._tcp.<domain>`; typically your IPA realm domain like `lin.example.com` |
| `{$IPA.DNS.TEST.NAME}` | `ipa01.example.com` | Set for your environment | **MANDATORY.** FQDN queried by `net.dns.perf` (should be resolvable via IPA DNS) |
| `{$IPA.DNS.NODATA.WINDOW}` | `15m` | Set for your environment | Time window for DNS nodata triggers. |
| `{$IPA.PKG.VERSION.MATCH}` | `version1\|version2` | Set for your environment | **MANDATORY.** Regex of approved package versions (applies to all discovered packages). Trigger requires a non-empty value. Example: `2.11.1-2.0.1.el10_1.1\|0.34.7-14.el10\|1.21.3-8.0.1.el10_0\|4.12.2-24.0.1.el10_1.1` |
| `{$IPA.KINIT.REALM}` | `EXAMPLE.COM` | Set for your environment | **MANDATORY.** Kerberos realm appended as `@REALM` for keytab test |
| `{$IPA.SSH.USER}` | *(empty)* | Set for your environment | MANDATORY. SSH username for login test (SSH agent check). |
| `{$IPA.SSH.PASS}` | *(empty)* | Set a secret on the host | MANDATORY. SSH password for login test (SSH agent check). |
| `{$IPA.SSH.HOME.FILE}` | `.ZABBIX` | Optional override | Marker file in user home directory to verify home availability. |
| `{$IPA.SSH.NODATA.WINDOW}` | `20m` | Optional override | Time window for SSH nodata trigger. |
| `{$IPA.PACKAGES.MATCH}` | `ipa-client\|sssd\|krb5\|oddjob-mkhomedir` | Optional override | Regex for package discovery filter (what should be tracked) |
| `{$IPA.CERT.EXPIRE.WARN}` | `7d` | Optional override | Warning threshold for IPA CA cert expiry (time left). |
| `{$IPA.DNS.RESP.TIME.WARN}` | `0.2s` | Set for your environment | Warning threshold for DNS response time (seconds). |
| `{$IPA.DNS.RESP.TIME.CRIT}` | `0.5s` | Set for your environment | Critical threshold for DNS response time (seconds). |
| `{$IPA.SSSD.LOG.ERROR}` | `ERROR\|Offline\|Failed` | Optional override | Regex of error patterns in SSSD logs (matches are reported by `logrt`) |
| `{$IPA.SSSD.LOG.WINDOW}` | `5m` | Optional override | Time window for log error trigger evaluation. |
| `{$IPA.TIMEZONE.MATCH}` | `Europe/Prague` | Optional override | Regex of expected timezone from timedatectl (leave empty to disable timezone check). |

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
