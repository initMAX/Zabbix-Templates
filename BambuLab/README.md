<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix BambuLab Template</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Passive monitoring of BambuLab printers via Zabbix Agent 2 MQTT plugin</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#access-details"><strong>Access details</strong></a> &nbsp;·&nbsp; <a href="#installation"><strong>Installation</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
This template monitors BambuLab 3D printers via MQTT using a Zabbix Agent 2 plugin.  
It collects print progress, temperatures, fans, AMS trays, lights, WiFi status, and ships with a ready-made dashboard.

Note: It works only as a passive check (Zabbix server or proxy polls the agent).

## Requirements
- **Zabbix 7.0 or higher**
- Zabbix **Agent 2** running on a host that can reach the printer
- Printer IP address, serial number (SN), and MQTT access code
- Correct Go plugin binary for your platform (**amd64** or **arm64**)

## Access details
- **Access code (password):** Bambu Handy app -> Devices -> select printer -> Settings -> Access code
- **Serial number (SN):** printer label or Bambu Handy app -> Devices -> select printer -> Printer info
- **MQTT username:** default is `bblp` and usually does not need to change

## Installation

### 1. Check CPU architecture
```bash
uname -m
```
`x86_64` = amd64, `aarch64` = arm64.

### 2. Download the plugin binary (pick only one)
Download only one Go plugin binary for your architecture. Do not download both.
If `/usr/libexec/zabbix` does not exist (no other Agent 2 plugins installed), create it first.

```bash
sudo mkdir -p /usr/libexec/zabbix
```

**amd64 (x86_64)**
```bash
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/BambuLab/7.0/dist/zabbix_agent2_plugin_bambulab_linux_amd64 -O /usr/libexec/zabbix/zabbix_agent2_plugin_bambulab_linux_amd64
```
```bash
sudo chown root:root /usr/libexec/zabbix/zabbix_agent2_plugin_bambulab_linux_amd64
```
```bash
sudo chmod 755 /usr/libexec/zabbix/zabbix_agent2_plugin_bambulab_linux_amd64
```
**arm64 (aarch64)**
```bash
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/BambuLab/7.0/dist/zabbix_agent2_plugin_bambulab_linux_arm64 -O /usr/libexec/zabbix/zabbix_agent2_plugin_bambulab_linux_arm64
```
```bash
sudo chown root:root /usr/libexec/zabbix/zabbix_agent2_plugin_bambulab_linux_arm64
```
```bash
sudo chmod 755 /usr/libexec/zabbix/zabbix_agent2_plugin_bambulab_linux_arm64
```

### 3. Download and edit the plugin config
```bash
sudo wget https://git.initmax.cz/initMAX-Public/zabbix-templates/-/raw/production/free/BambuLab/7.0/bambulab.conf -O /etc/zabbix/zabbix_agent2.d/plugins.d/bambulab.conf
sudo chown zabbix:zabbix /etc/zabbix/zabbix_agent2.d/plugins.d/bambulab.conf
```
Open `bambulab.conf` and **uncomment only one line** that matches your architecture (amd64 or arm64).  
Only one plugin line should be enabled.

Example edit:
```bash
sudo nano /etc/zabbix/zabbix_agent2.d/plugins.d/bambulab.conf
```
Uncomment the amd64 line if your CPU is `x86_64`:
```text
Plugins.BambuLab.Path=/usr/libexec/zabbix/zabbix_agent2_plugin_bambulab_linux_amd64
```

### 4. Test agent config (optional)
```bash
sudo -u zabbix zabbix_agent2 -T
```

### 5. Restart the agent
```bash
sudo systemctl restart zabbix-agent2
```

### 6. Test the plugin key (optional)
Replace the IP, serial number, and access code with your values.
```bash
sudo -u zabbix zabbix_agent2 -t bambulab.get["tls://192.168.1.50:8883","device/0123456789/report","bblp","ACCESS_CODE"]
```

### 7. Import template
If the test returns data, import [template](./7.0/template_bambulab_agent2_7.0.yaml) and link it to the host.

Optionally tune macro thresholds (see below).

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$BAMBU_BED_DELTA}` | `10` | Optional override | Bed temperature delta to trigger heating warning (°C). |
| `{$BAMBU_BED_HEAT_TIME}` | `10m` | Optional override | Bed heating timeout window. |
| `{$BAMBU_BED_TARGET_MIN}` | `40` | Optional override | Minimum bed target temperature to check heating issues (°C). |
| `{$BAMBU_DOOR_OPEN_TIME}` | `2m` | Optional override | Door open duration while printing before raising a warning. |
| `{$BAMBU_INTERVAL}` | `1m` | Optional override | Master item polling interval. |
| `{$BAMBU_NODATA}` | `5m` | Optional override | No data trigger period for MQTT status. |
| `{$BAMBU_NOZZLE_DELTA}` | `15` | Optional override | Nozzle temperature delta to trigger heating warning (°C). |
| `{$BAMBU_NOZZLE_HEAT_TIME}` | `5m` | Optional override | Nozzle heating timeout window. |
| `{$BAMBU_NOZZLE_TARGET_MIN}` | `150` | Optional override | Minimum nozzle target temperature to check heating issues (°C). |
| `{$BAMBU_PASS}` | *(empty)* | Set a secret on the host | Bambu access code / MQTT password. |
| `{$BAMBU_PAUSE_TIME}` | `10m` | Optional override | Print paused duration before raising a warning. |
| `{$BAMBU_SN}` | `0948BB531701177` | Set for your environment | Printer serial number (SN) used to build MQTT topic device/<SN>/report. |
| `{$BAMBU_TIMEOUT}` | `15s` | Optional override | Agent item timeout (must be <= agent Timeout). |
| `{$BAMBU_URL}` | `tls://192.0.2.1:8883` | Set for your environment | MQTT broker URL, e.g. `tls://192.0.2.1:8883` |
| `{$BAMBU_USER}` | `bblp` | Optional override | MQTT username (Bambu LAN mode usually uses `bblp`) |
| `{$BAMBU_WIFI_CRIT}` | `-80` | Optional override | WiFi RSSI critical threshold in dBm. |
| `{$BAMBU_WIFI_CRIT_FOR}` | `10m` | Optional override | WiFi RSSI critical duration. |
| `{$BAMBU_WIFI_WARN}` | `-75` | Optional override | WiFi RSSI warning threshold in dBm. |
| `{$BAMBU_WIFI_WARN_FOR}` | `30m` | Optional override | WiFi RSSI warning duration. |

<!-- INITMAX MACROS:END -->

Metrics, triggers, discovery, and the dashboard will populate automatically.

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
