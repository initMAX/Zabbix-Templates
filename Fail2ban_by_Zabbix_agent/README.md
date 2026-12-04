<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Fail2ban by Zabbix agent</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Auto‑discovery & monitoring of Fail2ban jails with built‑in dashboard</strong></p>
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
This template monitors Fail2ban on any Linux host using **a single `fail2ban‑client` call** per jail.  
It auto‑discovers all jails, tracks current/total bans & failed logins, triggers alerts on spikes, and ships with a ready‑made dashboard.

## Requirements
- **Zabbix 7.0 or higher**: the `7.0/` export for Zabbix 7.0 to 7.4, the `8.0/` export for 8.0 and newer
- Zabbix **Agent** running on the monitored host
- Fail2ban package (incl. `fail2ban-client`) installed
- UserParameter file `fail2ban.conf` placed in the agent’s *.d* directory
- Sudo rule allowing the agent to run `fail2ban-client` without password

## Setup
### 1. Deploy the configuration file
Download the latest [fail2ban.conf](./7.0/fail2ban.conf) and place it in the correct directory.

Zabbix Agent
```bash
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/Fail2ban_by_Zabbix_agent/7.0/fail2ban.conf -O /etc/zabbix/zabbix_agentd.d/fail2ban.conf
```
Zabbix Agent 2
```bash
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/Fail2ban_by_Zabbix_agent/7.0/fail2ban.conf -O /etc/zabbix/zabbix_agent2.d/fail2ban.conf
```

### 2. Grant access to Fail2ban
Create a dedicated sudoers drop‑in file (safer than editing `/etc/sudoers` directly):

#### write the rules
```bash
cat <<'EOF' | sudo tee /etc/sudoers.d/zabbix-fail2ban >/dev/null
zabbix ALL=(root) NOPASSWD: /usr/bin/fail2ban-client status
zabbix ALL=(root) NOPASSWD: /usr/bin/fail2ban-client status *
EOF
```

#### set correct permissions
```bash
sudo chmod 440 /etc/sudoers.d/zabbix-fail2ban
```

#### Finally restart the agent to load the new user‑parameter:

```bash
sudo systemctl restart zabbix-agent      # or zabbix-agent2
```

### 3. Test the agent keys
Run as *zabbix* user to verify discovery and status keys.

Zabbix Agent
```bash
sudo -u zabbix zabbix_agent  -t fail2ban.discovery
sudo -u zabbix zabbix_agent  -t fail2ban.status['sshd']
```
Zabbix Agent 2
```bash
sudo -u zabbix zabbix_agent2 -t fail2ban.discovery
sudo -u zabbix zabbix_agent2 -t fail2ban.status['sshd']
```

Example discovery output:  

```json
{"data":[{"{#JAIL}":"imapd"},{"{#JAIL}":"sshd"}]}
```

### 4. Import template

If the tests return data, import the template and link it to the host: metrics, triggers and the dashboard appear automatically.

Two variants exist: `Fail2ban by Zabbix agent` collects with passive checks (the host needs a Zabbix agent interface), `Fail2ban by Zabbix agent active` with active checks (the agent needs `ServerActive`, and `Hostname` equal to the host name in Zabbix). Import the one that matches the agent (**Data collection -> Templates -> Import**):

| Zabbix | Passive checks | Active checks |
|---|---|---|
| 7.0 to 7.4 | [7.0](./7.0/template_fail2ban_by_zabbix_agent_7.0.yaml) | [7.0](./7.0/template_fail2ban_by_zabbix_agent_active_7.0.yaml) |
| 8.0 and newer | [8.0](./8.0/template_fail2ban_by_zabbix_agent_8.0.yaml) | [8.0](./8.0/template_fail2ban_by_zabbix_agent_active_8.0.yaml) | The dashboard shows the banned IPs by jail as a doughnut and the jails by banned IPs and failed logins; the 8.0 export lists the jails with 7-day sparklines.

Assign it to your Linux host.

Optionally tune macro thresholds (see below).

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$CURRENTLY.BANNED.IPS.WARN}` | `5` | Set for your environment | Warning threshold: trigger when current banned IPs exceed this number. Override per jail with context, e.g. {$CURRENTLY.BANNED.IPS.WARN:nginx-botsearch} |
| `{$CURRENTLY.BANNED.IPS.EXCEEDS}` | `100` | Set for your environment | High threshold: trigger when current banned IPs exceed this number. Override per jail with context, e.g. {$CURRENTLY.BANNED.IPS.EXCEEDS:nginx-botsearch} |
| `{$FAIL2BAN.MATCHES}` | `.*` | Optional override | Regex: jails to include in discovery (default = all) |
| `{$FAIL2BAN.NOT_MATCHES}` | `TEST\|TEST2` | Optional override | Regex: jails to exclude from discovery |
| `{$SPIKE.IN.FAILED.LOGINS}` | `10` | Optional override | Threshold: number of new failed logins within {$SPIKE.IN.FAILED.LOGINS_TIME}. Override per jail with context, e.g. {$SPIKE.IN.FAILED.LOGINS:sshd} |
| `{$SPIKE.IN.FAILED.LOGINS_TIME}` | `5m` | Optional override | Time window used in spike trigger (e.g. 5m, 10m) |

<!-- INITMAX MACROS:END -->

### Per-jail thresholds (user macro context)

The ban-count and failed-login spike thresholds are evaluated per discovered jail, so a single global value rarely fits all of them. Bot/scanner jails (e.g. `nginx-botsearch`, `nginx-custom-badbots`) routinely keep a handful of IPs banned, which would otherwise create constant Warning noise.

Override the threshold for a specific jail by adding a **macro with context** on the host or template - the context is the `{#JAIL}` name:

| Macro | Effect |
|-------|--------|
| `{$CURRENTLY.BANNED.IPS.WARN:nginx-botsearch}` = `50` | Raise the Warning threshold for the noisy `nginx-botsearch` jail |
| `{$CURRENTLY.BANNED.IPS.WARN:dovecot}` = `20` | Tolerate more bans on `dovecot` before warning |
| `{$CURRENTLY.BANNED.IPS.EXCEEDS:nginx-custom-badbots}` = `500` | Raise the High threshold for `nginx-custom-badbots` |
| `{$SPIKE.IN.FAILED.LOGINS:sshd}` = `50` | Tolerate more failed logins on `sshd` before the spike alert |
| `{$CURRENTLY.BANNED.IPS.WARN}` (no context) | Default applied to every other jail |

Jails without a matching context macro fall back to the plain (context-less) default, so you only override the noisy ones.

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
