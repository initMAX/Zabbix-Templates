<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>SELinux by Zabbix agent 2 active</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>SELinux mode, auditd and AVC denials with Zabbix agent 2 in active mode</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#setup"><strong>Setup</strong></a> &nbsp;·&nbsp; <a href="#macros-used"><strong>Macros used</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
Monitors SELinux on a Linux host with Zabbix agent 2 in active mode: the running and the boot mode, the policy, auditd and the service that copies the AVC denials to `/var/log/selinux_denials.log`, and every AVC denial in that log, taken apart into what an administrator needs to fix it.

- **Mode** - the running mode (`/sys/fs/selinux/enforce`, `disabled` when the file is missing) and `SELINUX=` in `/etc/selinux/config`; a problem when either does not match `{$SELINUX.MODE.MATCHES}`, `enforcing` by default. A host that should run permissive gets `permissive` in the macro, `.*` switches the check off. The policy (`SELINUXTYPE=`) is shown next to them.
- **Collection** - the systemd state of `auditd.service` and of the denials logger (`{$SELINUX.LOGGER.SERVICE}`); a problem when either is not active, because then no denial reaches the log and the template would stay silent.
- **AVC denials** - one problem per denial, named after what happened: `SELinux: httpd denied write on file index.html (httpd_t → user_home_t)`. A blocked access is a warning; an access that was only logged, because the host or the domain runs permissive, is an information problem ending with `, permissive`, so the denials that will break something after a switch to enforcing are visible before it. The process, class, source domain and PID are tags; the problem closes after `{$TRIGGER.CLOSE.TIME}` without a new denial, or by hand.
- **Counts** - the denials per minute in total, blocked and permissive.
- **Availability** - a problem when the agent has sent no SELinux mode for 30 minutes.

The dashboard *SELinux* has two pages:

- *Overview*: one status row (mode, boot mode, policy, auditd, denials logger, blocked and permissive denials of the last 24 hours, all denials of the last 7 days), the blocked and permissive denials per hour over 7 days, the open problems, and the latest denials as a table: time, process, access, source and target type, blocked or permissive.
- *AVC records*: the denials with PID and full security contexts.

The 7.0 export has the same dashboard without colours in the text columns of the status row and without its sparkline, which Zabbix 7.0 does not offer there.

## Requirements
- **Zabbix 7.0 or higher**: the `7.0/` export for Zabbix 7.0 to 7.4, the `8.0/` export for 8.0 and newer
- **Zabbix agent 2 with active checks**: all items are active checks, so `ServerActive` and `Hostname` must be set in the agent configuration
- SELinux enabled and auditd running on the host
- The AVC denials copied to `/var/log/selinux_denials.log` by the denials logger shipped with the template (step 2); the initMAX wiki explains the approach ([EN](https://www.initmax.com/wiki/selinux-integration-with-zabbix-and-other-tools), [CZ](https://www.initmax.cz/wiki/selinux-integrace-se-zabbixem-a-dalsimi-nastroji))

## Setup
### 1. Check SELinux and auditd
Both have to run before the template can report anything.
```bash
getenforce
systemctl is-active auditd
```
A good answer is `Enforcing` and `active`. A host that runs `Permissive` on purpose needs `{$SELINUX.MODE.MATCHES}` set to `permissive` on the host after the import (step 5), or the template raises "SELinux: Mode is not enforcing".

### 2. Install the denials logger
A small service follows the audit log and copies every AVC denial into `/var/log/selinux_denials.log`, readable by the user `zabbix`; logrotate rotates that log weekly and restarts the service. Download the script, the systemd unit and the logrotate policy, then start the service:
```bash
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/SELinux_by_Zabbix_agent_2_active/8.0/scripts/selinux_denials_logger.sh -O /usr/local/bin/selinux_denials_logger.sh
sudo chmod 0550 /usr/local/bin/selinux_denials_logger.sh
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/SELinux_by_Zabbix_agent_2_active/8.0/selinux_denials_logger.service -O /etc/systemd/system/selinux_denials_logger.service
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/SELinux_by_Zabbix_agent_2_active/8.0/logrotate/selinux_denials_logger -O /etc/logrotate.d/selinux_denials_logger
sudo systemctl daemon-reload
sudo systemctl enable --now selinux_denials_logger.service
```
A host that already runs a logger of its own skips this step; a service with another name goes into `{$SELINUX.LOGGER.SERVICE}` on the host after the import (step 5), or the template raises "SELinux: Denials logger is not running".

### 3. Check the logger and the log
```bash
systemctl is-active selinux_denials_logger.service
sudo -u zabbix head -n 1 /var/log/selinux_denials.log
```
A good answer is `active`, followed by one AVC record or by nothing at all while there has been no denial. `Permission denied` means the user `zabbix` cannot read the log; `No such file or directory` means the service has not started.

### 4. Check the active checks of the agent
```bash
grep -E '^(ServerActive|Hostname)=' /etc/zabbix/zabbix_agent2.conf
```
Both lines have to be there, `ServerActive` with the address of the Zabbix server or proxy and `Hostname` exactly as the host is named in Zabbix. After a change, restart the agent:
```bash
sudo systemctl restart zabbix-agent2
```

### 5. Import the template
Import the export for your Zabbix version, [7.0](./7.0/template_selinux_by_zabbix_agent_2_active_7.0.yaml) for Zabbix 7.0 to 7.4 or [8.0](./8.0/template_selinux_by_zabbix_agent_2_active_8.0.yaml) for 8.0 and newer (**Data collection -> Templates -> Import**), and link it to the host.

### 6. Check the result
Within two minutes **Monitoring -> Latest data** shows the mode, the boot mode and the policy under the tag `component: selinux` and the denial counters under `component: avc`, and the host has the dashboard *SELinux*. A blocked access shows up within seconds as a problem such as `SELinux: httpd denied write on file index.html (httpd_t → user_home_t)`.

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$SELINUX.LOGGER.SERVICE}` | `selinux_denials_logger.service` | Set for your environment | systemd unit that copies the AVC denials from the audit log to `/var/log/selinux_denials.log`. Set the name of your service when it is not the one the wiki installs; a wrong name raises "SELinux: Denials logger is not running". |
| `{$SELINUX.MODE.MATCHES}` | `enforcing` | Optional override | Regular expression of the SELinux modes that are fine on this host, matched against the running and the boot mode (`enforcing`, `permissive`, `disabled`). Examples: `permissive`, `enforcing\|permissive`; `.*` switches both mode checks off. |
| `{$TRIGGER.CLOSE.TIME}` | `30m` | Optional override | Time without another AVC denial after which a denial problem closes on its own. |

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
