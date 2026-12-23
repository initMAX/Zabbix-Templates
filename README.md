<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix Templates</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Practical monitoring and alerting integrations for Zabbix.</strong><br>
Discover templates for infrastructure, networks, applications and security, plus notification media types.</p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->
<p><img src="./.readme/badge/zabbix.svg" alt="Zabbix compatibility: see individual template">
<img src="./.readme/badge/catalog.svg" alt="Templates and media types">
<img src="./.readme/badge/license.svg" alt="AGPLv3">
</p>
<!-- INITMAX BADGES:END -->

<p><a href="#getting-started"><strong>Getting started</strong></a> &nbsp;·&nbsp; <a href="#templates"><strong>Templates</strong></a> &nbsp;·&nbsp; <a href="#support--links"><strong>Support &amp; links</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

## Getting started

1. Choose a template or media type from the catalog below.
2. Read its README and select the file for your Zabbix version.
3. Follow its import and configuration instructions, then check the collected data or test a notification.

Requirements and supported versions are documented separately for each integration.

## Templates

This repository contains the following public Zabbix templates:

- [AD Group Sync by Zabbix agent](./AD_Group_Sync_by_Zabbix_agent)
  - This template creates Zabbix user groups and JIT provisioning mappings from the Active Directory groups of one container, read over WMI by Zabbix Agent.

- [AI on the edge device HTTP](./Meter_ESP32_by_HTTP)
  - This template integrates jomjol’s AI-on-the-Edge ESP32 meter project with Zabbix over HTTP.

- [AI on the edge device MQTT](./Meter_ESP32_by_MQTT)
  - This template integrates jomjol’s AI-on-the-Edge ESP32 meter project with Zabbix over MQTT via Zabbix Agent 2.

- [BambuLAB printers by Zabbix Agent 2](./BambuLab)
  - This template monitors BambuLab 3D printers via MQTT using a Zabbix Agent 2 plugin.

- [ClamAV by Zabbix agent](./ClamAV_by_Zabbix_agent)
  - Monitors ClamAV via Zabbix Agent: clamd and freshclam processes, signature database age and verification, and the scheduled scan results and infected files from its log.

- [CVE_2024_3094](./CVE_2024_3094)
  - Checks host for vulnerability CVE-2024-3094.

- [CVE_zabbix_threats](./CVE_zabbix_threats)
  - Evaluates Zabbix CVEs for the effective version and creates detailed alerts.

- [CVE_zabbix_threats_check (ARCHIVED)](./CVE_zabbix_threats_check)
  - Checks current Zabbix server version for CVEs and creates alerts. (ARCHIVED → [CVE_zabbix_threats](./CVE_zabbix_threats))

- [CVE_zabbix_threats_check_controlled_by_macro (ARCHIVED)](./CVE_zabbix_threats_check_controlled_by_macro)
  - Evaluates CVEs for different Zabbix server versions using a macro-defined version. (ARCHIVED → [CVE_zabbix_threats](./CVE_zabbix_threats))

- [EHEIM_Digital](./EHEIM_Digital)
  - Template for monitoring EHEIM Digital aquarium devices (chillers, feeders, filters, LED controllers) via their HTTP API.

- [Fail2ban by Zabbix agent](./Fail2ban_by_Zabbix_agent)
  - Template for Fail2ban with automatic jail discovery, metrics (counts + IP list), and ready‑made triggers/dashboard.

- [Firebird](./FirebirdDB)
  - This template monitors Firebird databases (v3+)

- [FreeIPA Client](./FreeIPA_Client)
  - Native-first monitoring for FreeIPA clients, including DNS resolver validation and response time checks.

- [FreeIPA Server](./FreeIPA_Server)
  - This template monitors FreeIPA Server health checks via ipa-healthcheck JSON output.

- [FS Switch S3270](./FS_Switch_S3270)
  - SNMP monitoring of FS S3270 switches - interfaces, CPU, memory, PSU and temperature.

- [FS Switch S3400](./FS_Switch_S3400)
  - SNMP monitoring of FS S3400 switches - interfaces, CPU, memory, PoE ports and PSU.

- [FS Switch S3900](./FS_Switch_S3900)
  - SNMP monitoring of FS S3900 switches - interfaces, CPU, memory, fans and PSU.

- [FS Switch S5810](./FS_Switch_S5810)
  - SNMP monitoring of FS S5810 switches - interfaces, CPU, memory, fans, PSU and temperature.

- [initMAX Zabbix MCP by HTTP](./initMAX_Zabbix_MCP_by_HTTP)
  - Checks MCP Server availability and Zabbix API health and runs a read-only `host_get` call. Enable `/metrics` to track usage, settings and telemetry delivery. Supports Zabbix 7.0, 7.4 and 8.0.

- [initMAX Zabbix MCP by OTLP](./initMAX_Zabbix_MCP_by_OTLP)
  - Uses metrics, traces and logs in Zabbix 8.0 APM to track usage by client and tool, 95th percentile latency, errors and gaps in telemetry. No MCP token is required.

- [LinkedIn followers](./LinkedIn_followers)
  - Monitors LinkedIn company follower counts without API access; see the template README for its setup and limitations.

- [Logstash](./Logstash)
  - Monitors Logstash instances via the Monitoring API (HTTP) - JVM, pipelines, events, and node health.

- [Media_HTML_Template](./Media_HTML_Template)
  - Reusable HTML email media type with severity-aware colors, light/dark mode support, and smart action buttons.

- [Media_WhatsApp](./Media_WhatsApp)
  - Integrates Zabbix notifications with WhatsApp Cloud API using webhook.

- [Multiple Website certificate by Zabbix agent 2](./Multiple_Website_certificate_by_Zabbix_agent_2)
  - Monitors multiple TLS/SSL certificates using Zabbix agent 2.

- [Net_Planet_Switch](./Net_Planet_Switch)
  - Monitors Planet switches.

- [Not Supported Items by Zabbix API](./Not_Supported_Items_by_Zabbix_API)
  - Counts Unsupported and No Longer Discovered Items on Host.

- [Open_Files](./Open_Files)
  - Checks OpenFiles settings for Zabbix server processes.

- [Proxmox Backup Server by HTTP](./Proxmox_Backup_Server_by_HTTP)
  - Agentless monitoring of Proxmox Backup Server (PBS) via the HTTP API - host metrics, automatic datastore discovery, garbage collection and backup freshness.

- [PrusaLink 3D Printer](./PrusaLink_3D_Printer)
  - Base template for monitoring Prusa 3D printers via PrusaLink HTTP API.

- [SELinux by Zabbix agent 2 active](./SELinux_by_Zabbix_agent_2_active)
  - SELinux mode, policy, auditd and the denials logger, and every AVC denial named after what it blocked (process, permission, object, source and target type), blocked or permissive, with a status dashboard.

- [SMSEagle (SMS & voice media type)](./Media_SMSEagle)
  - SMS and voice-call (TTS) notification media types for SMSEagle gateways, with two-way acknowledge by SMS.

- [SMSEagle by HTTP](./SMSEagle_by_HTTP)
  - Monitors SMSEagle SMS gateway devices via HTTP API v2 - modem status, signal strength, message counters, firmware, support, HA, services, and temperature sensors.

- [Solax_Solar_power_plant](./Solax_Solar_power_plant)
  - Template for monitoring Solax X3 - Hybrid using modbus protocol.

- [SSL_Labs_Certificate_Grade](./SSL_Labs_Certificate_Grade)
  - Zabbix template that checks public SSL/TLS configuration via the Qualys SSL Labs API.

- [Synology_Active_Backup_for_Business](./Synology_Active_Backup_for_Business)
  - Monitors Synology Active Backup for Business via SSH + SQLite - task and device discovery, backup status, and failure alerts.

- [Synology_NAS](./Synology_NAS)
  - Monitors Synology DiskStation via SNMP walk with dependent items and LLD.

- [TCP_UDP_Sockets](./TCP_UDP_Sockets)
  - Creates items for standard TCP/UDP socket checks.

- [Ubiquiti UniFi UAP Access Point](./Ubiquiti_UniFi_UAP_Access_Point)
  - SNMP monitoring of Ubiquiti UniFi access points - interfaces, CPU, memory, radios and clients.

- [Ubiquiti UniFi USW Pro Switch](./Ubiquiti_UniFi_USW_Pro_Switch)
  - SNMP monitoring of Ubiquiti UniFi USW Pro switches - interfaces, CPU, memory, fans and temperature.

- [Ubiquiti UniFi USW Switch](./Ubiquiti_UniFi_USW_Switch)
  - SNMP monitoring of Ubiquiti UniFi USW switches - interfaces, CPU and memory.

- [Windows Defender](./Windows_Defender_by_Zabbix_Agent)
  - Monitoring Microsoft Windows Defender via Zabbix Agent - protection states, signatures, scans and threat events from the event log.

- [Windows Update by Zabbix agent](./Windows_Update_by_Zabbix_Agent)
  - Monitors pending Windows updates and reboot requirements via Zabbix Agent - registry flag, update count, and no-data checks.

- [Zabbix DB tables size on ClickHouse by HTTP](./Zabbix_DB_tables_size_on_ClickHouse_by_HTTP)
  - Monitors the size and growth of the tables of a Zabbix database in ClickHouse over the ClickHouse HTTP interface.

- [Zabbix DB tables size on PostgreSQL by Zabbix agent 2](./Zabbix_DB_tables_size_on_PostgreSQL_by_Zabbix_agent_2)
  - Monitors the size and growth of every table of a Zabbix database on PostgreSQL, TimescaleDB hypertables included, through a custom query of the Zabbix agent 2 PostgreSQL plugin.

- [Zabbix_Server_version](./Zabbix_Server_version)
  - Checks Zabbix server version and triggers if not up to date.

## Support & links

- [Documentation and guides](https://www.initmax.com/wiki/)
- [initMAX services and support](https://www.initmax.com/)
- [info@initmax.com](mailto:info@initmax.com)
- [Report an issue](https://github.com/initMAX/Zabbix-Templates/issues)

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
