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
Monitors SELinux on a Linux host with Zabbix agent 2 in active mode: the current mode, the mode the host boots into, the auditd service, and every AVC denial that auditd writes to `/var/log/selinux_denials.log`.

- **Mode** - the running mode (`/sys/fs/selinux/enforce`, `disabled` when the file is missing) and `SELINUX=` in `/etc/selinux/config`; a problem when either does not match `{$SELINUX.MODE.MATCHES}`, `enforcing` by default. A host that should run permissive gets `permissive` in the macro, `.*` switches the check off.
- **auditd** - the systemd state of `auditd.service`; a problem when it is not active.
- **AVC denials** - one problem per denial with the process, PID and class as tags, closed after `{$TRIGGER.CLOSE.TIME}` without a new denial, and the number of denials per minute.
- **Availability** - a problem when the agent has sent no SELinux mode for 30 minutes.

The dashboard *SELinux* shows the current and the boot mode, the state of auditd, the AVC denials of the last hour and per hour, the open SELinux and auditd problems, and the latest denials with their process, contexts and class.

## Requirements
- **Zabbix 7.0 or higher**: the `7.0/` export for Zabbix 7.0 to 7.4, the `8.0/` export for 8.0 and newer
- **Zabbix agent 2 with active checks**: all items are active checks, so `ServerActive` and `Hostname` must be set in the agent configuration
- SELinux enabled and auditd running on the host
- The AVC denials written to `/var/log/selinux_denials.log`, readable by the user `zabbix`; the initMAX wiki describes how ([EN](https://www.initmax.com/wiki/selinux-integration-with-zabbix-and-other-tools), [CZ](https://www.initmax.cz/wiki/selinux-integrace-se-zabbixem-a-dalsimi-nastroji))

## Setup
### 1. Check SELinux and auditd
Both have to run before the template can report anything.
```bash
getenforce
systemctl is-active auditd
```
A good answer is `Enforcing` and `active`. A host that runs `Permissive` on purpose needs `{$SELINUX.MODE.MATCHES}` set to `permissive` on the host after the import (step 4), or the template raises "SELinux: Mode is not enforcing".

### 2. Check the denials log
Set up the log as the wiki describes, then read it as the agent will:
```bash
sudo -u zabbix head -n 1 /var/log/selinux_denials.log
```
No answer at all is fine while there has been no denial. `Permission denied` means the user `zabbix` cannot read the file; `No such file or directory` means the log is not set up yet.

### 3. Check the active checks of the agent
```bash
grep -E '^(ServerActive|Hostname)=' /etc/zabbix/zabbix_agent2.conf
```
Both lines have to be there, `ServerActive` with the address of the Zabbix server or proxy and `Hostname` exactly as the host is named in Zabbix. After a change, restart the agent:
```bash
sudo systemctl restart zabbix-agent2
```

### 4. Import the template
Import the export for your Zabbix version, [7.0](./7.0/template_selinux_by_zabbix_agent_2_active_7.0.yaml) for Zabbix 7.0 to 7.4 or [8.0](./8.0/template_selinux_by_zabbix_agent_2_active_8.0.yaml) for 8.0 and newer (**Data collection -> Templates -> Import**), and link it to the host.

### 5. Check the result
Within two minutes **Monitoring -> Latest data**, tag `source: selinux`, shows the SELinux mode and the boot mode, and the host has the dashboard *SELinux*. A denial shows up as a problem `SELinux blocked: ...` within seconds.

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$SELINUX.MODE.MATCHES}` | `enforcing` | Optional override | Regular expression of the SELinux modes that are fine on this host, matched against the running and the boot mode (`enforcing`, `permissive`, `disabled`). Examples: `permissive`, `enforcing\|permissive`; `.*` switches both mode checks off. |
| `{$TRIGGER.CLOSE.TIME}` | `30m` | Optional override | This trigger will automatically close after {$TRIGGER.CLOSE.TIME} if no further blocked applications are detected. |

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
