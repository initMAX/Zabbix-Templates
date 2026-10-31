<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix ClamAV Template</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Monitoring ClamAV daemons, signature database and scan results via Zabbix Agent</strong></p>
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
This template monitors ClamAV on Linux hosts via Zabbix Agent: the `clamd` and `freshclam`
daemons, the freshness and integrity of the signature database, and the results of the scheduled
scan read from its log.

- **Signature database** - the agent returns the plain-text output of `sigtool --info` through a
  UserParameter; the template converts it to JSON and exposes its fields through dependent items.
  The build time detects a stale database, the signature verification result raises a
  high-severity alert when it is not `OK.`.
- **Daemons** - `proc.num` counts the running `clamd` and `freshclam` processes.
- **Scan log** - active log items read the file your scheduled scan appends to: one `FOUND` line
  per infected file, and the `SCAN SUMMARY` block of every finished scan.

## What is monitored
- **clamd and freshclam** - number of running processes, alert when a daemon is not running
  (hosts without the daemon set the minimum to 0).
- **Database freshness** - build time of the installed ClamAV signature database, with warning and
  high-severity thresholds.
- **Signature database** - signature count and ClamAV database version.
- **Database verification** - digital signature verification result (`OK` or `FAIL`).
- **Infected files** - counter of `FOUND` lines in the scan log, the lines themselves (file and
  signature), alert when a file was found in the last `{$CLAMAV.INFECTED.PERIOD}`.
- **Scan results** - infected files, scanned files and duration of the last finished scan, alert
  when no scan finished for `{$CLAMAV.SCAN.NODATA}`.
- **Collectors** - no-data alerts for the database info and for the scan log.

## Requirements
- **Zabbix 7.0 or higher**
- Linux host with **Zabbix Agent** or **Agent 2**, reachable on its agent interface (the database and process items are passive checks) **and** active checks configured (`ServerActive` and `Hostname`; the scan log items are active checks)
- ClamAV with `sigtool` and a signature database kept up to date by `freshclam` (`/var/lib/clamav/daily.cld` or `daily.cvd`)
- A scheduled scan (`clamscan` or `clamdscan` with `--log`) appending to `/var/log/clamav/scan.log`, or any other file you put into `{$CLAMAV.SCAN.LOG}`
- The `zabbix` user must be able to read the signature database and the scan log

## Setup
### 1. Check that sigtool and the database are there
ClamAV keeps the daily signature database as `daily.cvd`, and as `daily.cld` once `freshclam` has
applied the first incremental update. The command uses whichever of the two the host has, and runs
`sigtool` as the `zabbix` user - exactly what the agent will do later:
```bash
f=/var/lib/clamav/daily.cld; [ -f "$f" ] || f=/var/lib/clamav/daily.cvd; sudo -u zabbix /usr/bin/sigtool --info "$f"
```
The output starts with `File: /var/lib/clamav/daily...` and has to end with `Verification OK.`. If `sigtool` is missing, install ClamAV first
(`sudo dnf install clamav clamav-update` or `sudo apt install clamav clamav-freshclam`) and run
`sudo freshclam` once.

If the command fails with *Permission denied*, let the agent account read the database:
```bash
sudo usermod -aG clamav zabbix
```

### 2. Prepare the scan log
`clamscan` and `clamdscan` create their log with mode `0640`, owner `root`, which the agent cannot
read. Give the file the `zabbix` group once - the scan keeps appending to it, and an existing log
keeps its content:
```bash
sudo mkdir -p /var/log/clamav
sudo touch /var/log/clamav/scan.log
sudo chown root:zabbix /var/log/clamav/scan.log
sudo chmod 0640 /var/log/clamav/scan.log
sudo -u zabbix test -r /var/log/clamav/scan.log && echo readable
```
The answer has to be `readable`.

If the host has no scheduled scan yet, add one - this example scans `/home` every night at 02:30
and appends the result to the log:
```bash
echo '30 2 * * * root /usr/bin/clamscan --recursive --infected --log=/var/log/clamav/scan.log /home >/dev/null 2>&1' | sudo tee /etc/cron.d/clamav-scan
```
A scan you already have only needs `--log=/var/log/clamav/scan.log` added to its command, or the
macro `{$CLAMAV.SCAN.LOG}` on the host pointed at the file it writes - readable by `zabbix` the same
way.

### 3. Download agent config (pick Agent or Agent 2)
Download **only one** file (`clamav.conf`). It defines the `clamav.status` UserParameter and picks
`daily.cld` or `daily.cvd` by itself, whichever the host has.

Zabbix Agent
```bash
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/ClamAV_by_Zabbix_agent/7.0/clamav.conf -O /etc/zabbix/zabbix_agentd.d/clamav.conf
sudo chown zabbix:zabbix /etc/zabbix/zabbix_agentd.d/clamav.conf
```

Zabbix Agent 2
```bash
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/ClamAV_by_Zabbix_agent/7.0/clamav.conf -O /etc/zabbix/zabbix_agent2.d/clamav.conf
sudo chown zabbix:zabbix /etc/zabbix/zabbix_agent2.d/clamav.conf
```

The file holds a single line:
```text
UserParameter=clamav.status,f=/var/lib/clamav/daily.cld; [ -f "$f" ] || f=/var/lib/clamav/daily.cvd; /usr/bin/sigtool --info "$f"
```

### 4. Check that active checks are configured
The scan log items are active checks: the agent reads the file itself and sends the result to the
server named in `ServerActive`, under the name in `Hostname`. Print both lines:

Zabbix Agent
```bash
grep -E '^(ServerActive|Hostname)=' /etc/zabbix/zabbix_agentd.conf
```
Zabbix Agent 2
```bash
grep -E '^(ServerActive|Hostname)=' /etc/zabbix/zabbix_agent2.conf
```
`ServerActive` has to name your Zabbix server or proxy, and `Hostname` has to be exactly the host
name the host has in Zabbix. An empty answer means the two lines are missing - add them to that file.

### 5. Restart agent
Zabbix Agent
```bash
sudo systemctl restart zabbix-agent
```
Zabbix Agent 2
```bash
sudo systemctl restart zabbix-agent2
```

### 6. Test items
Zabbix Agent
```bash
sudo -u zabbix zabbix_agentd -t clamav.status
sudo -u zabbix zabbix_agentd -t 'proc.num[clamd]'
sudo -u zabbix zabbix_agentd -t 'proc.num[freshclam]'
```
Zabbix Agent 2
```bash
sudo -u zabbix zabbix_agent2 -t clamav.status
sudo -u zabbix zabbix_agent2 -t 'proc.num[clamd]'
sudo -u zabbix zabbix_agent2 -t 'proc.num[freshclam]'
```
The first answer has to contain the `Build time`, `Version`, `Signatures` and `Verification OK.`
lines. The two counters answer `[s|1]` when the daemon runs. `[s|0]` for `clamd` means the host
scans with `clamscan` only - set `{$CLAMAV.CLAMD.PROC.MIN}` to `0` on the host after the import;
`[s|0]` for `freshclam` means the updater runs from cron - set `{$CLAMAV.FRESHCLAM.PROC.MIN}` to `0`.

### 7. Import template
Import [`template_clamav_by_zabbix_agent_7.0.yaml`](./7.0/template_clamav_by_zabbix_agent_7.0.yaml)
(**Data collection -> Templates -> Import**) and link it to the host. The host needs a Zabbix agent
interface.

### 8. Check the result
After the first polling interval (`{$CLAMAV.INTERVAL}`, one hour by default - use **Execute now** on
the `ClamAV: Database info RAW` item to skip the wait) the database and process values show up in
**Monitoring -> Latest data**, filter by tag `component: clamav`, `clamd` or `freshclam`.

The scan items (tag `component: scan`) only see lines appended after the agent picked them up, so
they fill in when the next scheduled scan finishes. To see them now, run one small scan:
```bash
sudo /usr/bin/clamscan --infected --log=/var/log/clamav/scan.log /etc/hostname
```
Within a minute `ClamAV: Last scan: Infected files` shows `0`, `Scanned files` shows `1` and
`Duration` shows how long the scan took. `ClamAV: Infected files detected` reports `0` every
minute as long as the log gets no `FOUND` line.

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$CLAMAV.CLAMD.PROC.MIN}` | `1` | Optional override | Minimum number of running clamd processes before the trigger fires.<br><br>Set to 0 on a host that scans with clamscan only and does not run the daemon. |
| `{$CLAMAV.FRESHCLAM.PROC.MIN}` | `1` | Optional override | Minimum number of running freshclam processes before the trigger fires.<br><br>Set to 0 on a host that runs freshclam from cron instead of as a daemon. |
| `{$CLAMAV.INFECTED.PERIOD}` | `1d` | Optional override | How long the "Infected files detected" problem stays open after the last FOUND line<br>in the scan log.<br><br>A scheduled scan that finds the same file again keeps the problem open. |
| `{$CLAMAV.INTERVAL}` | `1h` | Optional override | How often the database info is read.<br><br>ClamAV rebuilds the database a few times a day at most, so there is nothing to<br>gain from a shorter interval - and every check starts a process on the host. |
| `{$CLAMAV.NODATA}` | `3h` | Optional override | How long the database info may be missing before the no-data trigger fires.<br><br>Keep it at a few multiples of {$CLAMAV.INTERVAL}. The same window covers the scan<br>log items, which report every minute. |
| `{$CLAMAV.SCAN.LOG}` | `/var/log/clamav/scan.log` | Optional override | The log file the scheduled scan appends to (clamscan or clamdscan with --log), read<br>by the active log items.<br><br>The zabbix user has to be able to read it; the README shows how to create it. A<br>host that uses clamd through another application can point this at the clamd log<br>instead - the FOUND lines are the same there, only the scan summary items stay<br>empty. |
| `{$CLAMAV.SCAN.NODATA}` | `2d` | Optional override | How long the scan log may go without a finished scan before the no-scan trigger<br>fires.<br><br>Keep it above the interval of the scheduled scan: 2d for a daily scan, 8d for a<br>weekly one. |
| `{$CLAMAV.UPDATE.HIGH}` | `7d` | Optional override | Age of the signature database at which the HIGH trigger fires.<br><br>Should be larger than {$CLAMAV.UPDATE.WARN}. Zabbix time suffixes are accepted, so<br>7d, 168h and 604800 all mean the same thing. |
| `{$CLAMAV.UPDATE.WARN}` | `3d` | Optional override | Age of the signature database at which the WARNING trigger fires.<br><br>Zabbix time suffixes are accepted, so 3d, 72h and 259200 all mean the same thing. |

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
