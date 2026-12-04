<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix Windows Update Template</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Monitoring pending Windows updates and restart requirements via Zabbix Agent</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#what-is-monitored"><strong>What is monitored</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#setup"><strong>Setup</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
This template monitors pending Microsoft Windows updates and the pending-reboot flag on Windows
hosts via Zabbix Agent. The reboot requirement is collected from the Windows registry through an
active check. Pending updates are searched through the Windows Update Agent over COM with a
passive `system.run` item; a dependent item counts the returned updates.

The update search may take several minutes when Windows Update or WSUS has not checked in recently.
The raw JSON result is retained so it is possible to review which updates were pending at the time.

## What is monitored
- **Restart requirement** - whether Windows has created the `RebootRequired` registry key.
- **Pending updates** - titles of updates reported as neither installed nor hidden by Windows Update.
- **Update count** - number of pending updates, with a warning threshold controlled by a macro.
- **Collection health** - no-data alert when the update search stops delivering results.

## Requirements
- **Zabbix 7.0 or higher**
- Windows host with **Zabbix Agent or Agent 2 version 7.0 or higher** - older agents ignore the 3-minute item timeout the update search needs
- Agent interface reachable from the server or proxy (the update search is a passive check) **and** active checks configured (`ServerActive` and `Hostname`; the reboot flag is an active check)
- Windows Update Agent or WSUS available to the host
- The agent service running as **LocalSystem** (the default) or another account that may use the Windows Update Agent over COM

## Setup
All commands are for an **elevated PowerShell** (right-click **Windows PowerShell** -> **Run as
administrator**) on the monitored Windows host. Paths are those of the official Zabbix MSI
installer; if the agent was installed elsewhere, change the path in steps 2 and 3.

Not sure which agent the host runs? This prints the service name - `Zabbix Agent 2` or `Zabbix Agent`:
```powershell
Get-Service "Zabbix Agent*"
```

### 1. Check that the update search works
```powershell
(New-Object -ComObject Microsoft.Update.Session).CreateupdateSearcher().Search('IsHidden=0 and IsInstalled=0').Updates | Select-Object Title | ConvertTo-Json
```
It takes from a few seconds to a few minutes. A JSON list of update titles - or no output at all when
nothing is pending - means the host is ready. A red error instead means the Windows Update service
cannot be reached from this account; fix that first, the template cannot work around it.

### 2. Download agent config (pick Agent or Agent 2)
Download **only one** file (`windows_update.conf`). It allows exactly the one `system.run` command
this template uses; every other remote command stays denied.

Zabbix Agent 2
```powershell
$dir = "$env:ProgramFiles\Zabbix Agent 2\zabbix_agent2.d"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
Invoke-WebRequest -Uri "https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/Windows_Update_by_Zabbix_Agent/7.0/windows_update.conf" -OutFile "$dir\windows_update.conf"
```

Zabbix Agent
```powershell
$dir = "$env:ProgramFiles\Zabbix Agent\zabbix_agentd.d"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
Invoke-WebRequest -Uri "https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/Windows_Update_by_Zabbix_Agent/7.0/windows_update.conf" -OutFile "$dir\windows_update.conf"
```

The file holds a single rule:
```text
AllowKey=system.run["powershell \"(New-Object -ComObject Microsoft.Update.Session).CreateupdateSearcher().Search('IsHidden=0 and IsInstalled=0').Updates|Select-Object Title |ConvertTo-Json\""]
```
No `DenyKey` line is needed: the agent denies `system.run[*]` by itself after all configured rules.

### 3. Make sure the agent reads that directory
Zabbix Agent 2
```powershell
(Select-String -Path "$env:ProgramFiles\Zabbix Agent 2\zabbix_agent2.conf" -Pattern '^Include=').Line
```
Zabbix Agent
```powershell
(Select-String -Path "$env:ProgramFiles\Zabbix Agent\zabbix_agentd.conf" -Pattern '^Include=').Line
```
An agent installed from the official MSI already answers with a line that ends in `zabbix_agent2.d\`
(or `zabbix_agentd.d\`) - then there is nothing to do. Only if no line points at the directory from
step 2, open the agent configuration file in Notepad (as administrator) and add one line to its end:
```text
Include=C:\Program Files\Zabbix Agent 2\zabbix_agent2.d\
```

### 4. Restart agent
Stop, wait, start - and look at the last line. **Do not use `Restart-Service`**: on Windows the agent
is often started again before the old process has let go of port 10050, the new one then exits with
`bind() ... failed` in its log, the service stays **Stopped** and the command reports no error.

Zabbix Agent 2
```powershell
Stop-Service "Zabbix Agent 2"; Start-Sleep -Seconds 5; Start-Service "Zabbix Agent 2"; Get-Service "Zabbix Agent 2"
```
Zabbix Agent
```powershell
Stop-Service "Zabbix Agent"; Start-Sleep -Seconds 5; Start-Service "Zabbix Agent"; Get-Service "Zabbix Agent"
```
The `Status` column has to say `Running`.

### 5. Import template
Import [`template_windows_update_by_zabbix_agent_7.0.yaml`](./7.0/template_windows_update_by_zabbix_agent_7.0.yaml)
(**Data collection -> Templates -> Import**) and link it to the Windows host.

### 6. Test item
Open the host's item **Windows Update: Pending updates RAW**, press **Test -> Get value and test**.
The dialog then shows `[...` in **Value** and the list of update titles in **Result** (an empty value is
correct too - nothing is pending). What the other answers mean:

| Answer | Cause | Fix |
|---|---|---|
| `Unknown metric system.run` (Agent 2) or `Unsupported item key.` (Agent) | the agent did not load `windows_update.conf` | repeat steps 2 to 4 |
| `Timeout while executing a shell script.` | the agent - or the server or proxy asking it - is older than 7.0 and ignores the 3-minute item timeout | upgrade to 7.0 or higher |
| `Get value from agent failed: cannot connect to ...` | the agent is not running or port 10050 is closed | step 4, then the Windows firewall |

The same texts show up as the item error in **Data collection -> Hosts -> Items** when the template is
linked before the agent is configured.

### 7. Check the result
After the first polling intervals the values show up in **Monitoring -> Latest data**, filter by
tag `component: windows update`. Review `{$WU.COUNT.WARN}` before enabling alerting, and keep
`{$WU.NODATA}` above one day - an unchanged update list is stored only once a day. For the same
reason a changed `{$WU.COUNT.WARN}` takes effect with the next stored value: when the list of pending
updates changes, or within a day at the latest.

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$WU.COUNT.WARN}` | `10` | Optional override | How many pending updates are tolerated before the trigger fires.<br><br>Set it to 1 to be told about any pending update at all; raise it on machines that<br>are patched on a slow cycle. |
| `{$WU.INTERVAL}` | `1h` | Optional override | How often the list of pending updates is fetched.<br><br>Every check runs a PowerShell process and a search against Windows Update or WSUS,<br>which takes minutes on a machine that has not checked in for a while. There is<br>nothing to gain from a shorter interval. |
| `{$WU.NODATA}` | `2d` | Optional override | How long the update search may deliver nothing before the no-data trigger fires.<br><br>Has to stay above one day, because the master item stores an unchanged list only<br>once a day. |
| `{$WU.REBOOT.INTERVAL}` | `10m` | Optional override | How often the pending-reboot flag is read from the registry. This check is cheap - it only reads the registry. |

<!-- INITMAX MACROS:END -->

<br>
<br>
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
