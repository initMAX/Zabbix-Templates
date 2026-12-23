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
<p><strong>Auto-discovery & monitoring of Fail2ban jails with built-in dashboard</strong></p>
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
This template monitors Fail2ban on any Linux host using **a single `fail2ban-client` call** per jail.  
It auto-discovers all jails, tracks current/total bans & failed logins, triggers alerts on spikes, and ships with a ready-made dashboard.

## Requirements
- **Zabbix 7.0 or higher**: the `7.0/` export for Zabbix 7.0 to 7.4, the `8.0/` export for 8.0 and newer
- Zabbix agent or Zabbix agent 2 on the monitored host
- Fail2ban with `fail2ban-client` in `/usr/bin`
- The agent configuration file `fail2ban.conf` shipped with the template (step 2)
- A sudo rule that lets the user `zabbix` read the status of Fail2ban without a password (step 3)

## Setup
### 1. Check Fail2ban
```bash
sudo /usr/bin/fail2ban-client status
```
A good answer lists the jails in the line `Jail list:`, for example `sshd`. `command not found` means Fail2ban is not installed or `fail2ban-client` is not in `/usr/bin`.

### 2. Download the agent configuration
The file holds two `UserParameter` lines: the jail discovery and the status of one jail. Download it into the include directory of your agent.

Zabbix agent:
```bash
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/Fail2ban_by_Zabbix_agent/8.0/fail2ban.conf -O /etc/zabbix/zabbix_agentd.d/fail2ban.conf
```
Zabbix agent 2:
```bash
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/Fail2ban_by_Zabbix_agent/8.0/fail2ban.conf -O /etc/zabbix/zabbix_agent2.d/fail2ban.conf
```

### 3. Allow the agent to read Fail2ban
`fail2ban-client` needs root. A sudoers drop-in file lets the user `zabbix` run the two status commands, and nothing else, without a password:
```bash
sudo tee /etc/sudoers.d/zabbix-fail2ban >/dev/null <<'EOF'
zabbix ALL=(root) NOPASSWD: /usr/bin/fail2ban-client status
zabbix ALL=(root) NOPASSWD: /usr/bin/fail2ban-client status *
EOF
sudo chmod 0440 /etc/sudoers.d/zabbix-fail2ban
sudo visudo -c -f /etc/sudoers.d/zabbix-fail2ban
```
A good answer of the last command ends with `parsed OK`.

### 4. Restart the agent
Zabbix agent:
```bash
sudo systemctl restart zabbix-agent
```
Zabbix agent 2:
```bash
sudo systemctl restart zabbix-agent2
```

### 5. Test the agent keys
Run both keys as the user `zabbix`, with the jail from step 1 in the second one.

Zabbix agent:
```bash
sudo -u zabbix zabbix_agentd -t fail2ban.discovery
sudo -u zabbix zabbix_agentd -t 'fail2ban.status[sshd]'
```
Zabbix agent 2:
```bash
sudo -u zabbix zabbix_agent2 -t fail2ban.discovery
sudo -u zabbix zabbix_agent2 -t 'fail2ban.status[sshd]'
```
A good answer of the discovery is the list of jails, for example `{"data":[{"{#JAIL}":"sshd"}]}`; the status starts with `Status for the jail: sshd` and lists the failed logins and the banned IPs. `sudo: a password is required` means the sudo rule of step 3 is missing or does not match; an answer without any data means the file of step 2 is not in the include directory of the agent.

### 6. Import the template
Two variants exist: `Fail2ban by Zabbix agent` collects with passive checks (the host needs a Zabbix agent interface), `Fail2ban by Zabbix agent active` with active checks (the agent needs `ServerActive`, and `Hostname` equal to the host name in Zabbix). Import the one that matches the agent (**Data collection -> Templates -> Import**) and link it to the host:

| Zabbix | Passive checks | Active checks |
|---|---|---|
| 7.0 to 7.4 | [7.0](./7.0/template_fail2ban_by_zabbix_agent_7.0.yaml) | [7.0](./7.0/template_fail2ban_by_zabbix_agent_active_7.0.yaml) |
| 8.0 and newer | [8.0](./8.0/template_fail2ban_by_zabbix_agent_8.0.yaml) | [8.0](./8.0/template_fail2ban_by_zabbix_agent_active_8.0.yaml) |

### 7. Check the result
Within an hour, or at once after **Execute now** on the rule `Fail2ban discovery`, **Monitoring -> Latest data**, tag `component: jail`, shows the banned IPs and the failed logins of every jail, and the host has the dashboard *Fail2ban*. Its page *Overview* shows the service state, the jails by banned IPs and by failed logins, the banned IPs as a doughnut, the problems of the template and both counts over time; the page *Jails* shows every item of every jail with the selected one in detail. In the `7.0/` export the jails are a *Data overview* table and the detail is a graph of the selected item.

The thresholds are macros (below); a jail that bans a lot by design gets its own value through a macro with context.

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$CURRENTLY.BANNED.IPS.WARN}` | `5` | Set for your environment | Warning threshold: trigger when current banned IPs exceed this number. Override per jail with context, e.g. {$CURRENTLY.BANNED.IPS.WARN:nginx-botsearch} |
| `{$CURRENTLY.BANNED.IPS.EXCEEDS}` | `100` | Set for your environment | High threshold: trigger when current banned IPs exceed this number. Override per jail with context, e.g. {$CURRENTLY.BANNED.IPS.EXCEEDS:nginx-botsearch} |
| `{$FAIL2BAN.MATCHES}` | `.*` | Optional override | Regex: jails to include in discovery (default = all) |
| `{$FAIL2BAN.NODATA_TIMEOUT}` | `30m` | Optional override | Time without a jail status after which the jail raises "Failed to fetch jail status". |
| `{$FAIL2BAN.NOT_MATCHES}` | `CHANGE_IF_NEEDED` | Optional override | Regex: jails to exclude from discovery |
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
