<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix AD Group Sync Template</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Creating Zabbix user groups and JIT provisioning mappings from Active Directory groups via Zabbix Agent</strong></p>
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
This template keeps the Zabbix user groups and the provisioning mappings of a user directory in
step with one container of Active Directory groups. A Zabbix Agent on a domain-joined Windows host
reads the group list over WMI from the LDAP namespace (`root\directory\ldap`). A dependent item
then compares the list with Zabbix through the Zabbix API: it creates the user groups that are
missing, adds a provisioning mapping for each of them to the user directory (LDAP or SAML with JIT
provisioning enabled) and assigns a role by name - an administrator role to groups matching a
pattern, a default role to the rest.

Nothing is renamed or deleted. Zabbix groups that no longer exist in AD are only reported, and the
first run can be a dry run that shows what would be created without writing anything.

## What is monitored
- **AD groups** - number of groups in the monitored container, with an informational trigger on
  every change.
- **Synchronization result** - user groups created, mappings added, groups still waiting for the
  next run and the run time of the script.
- **Groups without an AD counterpart** - Zabbix user groups that are not in AD any more and are not
  excluded by the ignore pattern.
- **Collection health** - no-data triggers for the AD query and for the synchronization itself, a
  trigger with the message of a failed run, and a warning when the script gets close to the 10-second
  limit Zabbix gives a preprocessing step.

## Requirements
- **Zabbix 7.0 or higher**
- Windows host **joined to the domain**, with **Zabbix Agent or Agent 2 version 7.0 or higher**:
  older agents ignore the item timeout and give up after their own 3 seconds, which a directory
  query may exceed
- The agent service runs under an account that can read the directory; the default LocalSystem
  account of a domain member can
- A Zabbix API token of a user with the **Super admin** role (the script creates user groups and
  updates the user directory)
- A user directory (LDAP or SAML) with **JIT provisioning enabled** - the template maintains its
  provisioning groups, it does not create the directory
- The Zabbix server, or the proxy that monitors the host, can reach the Zabbix API URL: the
  synchronization runs as a preprocessing step on the server or proxy, not on the agent

## Setup
All PowerShell commands are for an **elevated PowerShell** (right-click -> Run as administrator) on
the Windows host the template will be linked to. To see which agent is installed:

```powershell
Get-Service "Zabbix Agent*"
```

### 1. Check that the host can read the AD groups
Run the WMI query the master item will run, with the container the template should synchronize.
Keep the `%` wildcards and the `like` operator; the query takes a few seconds on a large container.

```powershell
Get-CimInstance -Namespace "root\directory\ldap" -Query "select DS_name from DS_Group where ADSIPath like '%OU=ZABBIX_Groups,DC=example,DC=com%'" | Select-Object DS_name
```

A good answer is one line per group. An empty answer means the container path does not match:
check the OU and DC parts against **Active Directory Users and Computers**. An error mentioning the
namespace means the host is not joined to the domain; the template cannot work around that.

### 2. Check the agent version
Both agents print their version with `-V`; the first line has to start with 7.0 or higher.

```powershell
& "$env:ProgramFiles\Zabbix Agent 2\zabbix_agent2.exe" -V
```

For the classic agent use `& "$env:ProgramFiles\Zabbix Agent\zabbix_agentd.exe" -V`. An older
agent works, but a slow directory query then ends in **No data** because the agent stops after 3
seconds; upgrade it or raise `Timeout=` in its configuration file.

### 3. Create the API token
In the Zabbix frontend open **Users -> API tokens -> Create API token**. Choose a user with the
**Super admin** role (a dedicated user is best), set an expiry date and copy the token: it is shown
only once. The template stores it in the secret macro `{$AD.SYNC.API.TOKEN}`.

### 4. Check the user directory
Open **Users -> Authentication**, the **LDAP settings** or **SAML settings** tab, and open the user
directory the groups belong to. **Enable JIT provisioning** has to be checked and the directory has
to have a name; the script refuses a directory without provisioning with the message
`user directory "<name>" has JIT provisioning disabled`. Note the name for the next steps.

### 5. Import the template
Download [`template_ad_group_sync_zabbix_agent_7.0.yaml`](./7.0/template_ad_group_sync_zabbix_agent_7.0.yaml)
and import it in **Data collection -> Templates -> Import**. Link it to the Windows host from step 1;
the host needs a Zabbix agent interface because the master item is a passive check.

### 6. Set the macros on the host
Open the host, tab **Macros -> Inherited and host macros**, and change these values:

| Macro | Set it to |
|---|---|
| `{$AD.SYNC.API.TOKEN}` | the token from step 3 |
| `{$AD.SYNC.LDAP.ADSIPATH}` | the container from step 1, with the `%` wildcards |
| `{$AD.SYNC.USERDIRECTORY}` | the directory name from step 4 (leave empty when there is only one) |
| `{$AD.SYNC.API.URL}` | the API URL of your frontend, if it is not `http://localhost/api_jsonrpc.php` on the server |
| `{$AD.SYNC.DRY_RUN}` | `1` for the first run |

### 7. Run it once and read the result
Open the host's items, select **Get AD groups** and click **Execute now**. Then open
**Monitoring -> Latest data**, filter the host and open the history of **Synchronize AD groups**.
It is a JSON document; with the dry run on, `created_groups` and `created_mappings` list what the
next real run will do and nothing has been written yet. **Sync: Last error** has to be empty.

| Sync: Last error says | Cause | Fix |
|---|---|---|
| `userdirectory.get: Invalid params. Not authorized.` | wrong or expired token | create a new token, step 3 |
| `user directory "..." does not exist` | the name in `{$AD.SYNC.USERDIRECTORY}` differs | copy the name from step 4 |
| `user directory "..." has JIT provisioning disabled` | provisioning is off | enable it in step 4 |
| `role "..." does not exist` | a role macro holds a name Zabbix does not have | check **Users -> User roles** |
| `userdirectory.get: HTTP <status>` with a status other than 200, or a connection error | the server cannot reach `{$AD.SYNC.API.URL}` | set the URL the server or proxy can open |

### 8. Switch the dry run off
Set `{$AD.SYNC.DRY_RUN}` on the host back to `0` and click **Execute now** on **Get AD groups**
again. **Sync: Created user groups** shows how many groups this run created and
**Users -> User groups** lists them. At most `{$AD.SYNC.CREATE.LIMIT}` groups are created per run
(20 by default), so a large container is finished by the following runs;
**Sync: Groups waiting to be created** counts down to 0 as that happens. From now on the
synchronization repeats every `{$AD.SYNC.INTERVAL}`.

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$AD.SYNC.API.TOKEN}` | *(empty)* | Set a secret on the host | Zabbix API token used to create user groups and update the user directory. Needs a<br>Super admin role. Create it in Users - API tokens for a dedicated user and give it an<br>expiry: the script sends it to whatever {$AD.SYNC.API.URL} points at, so whoever may<br>edit that macro on the host can also receive the token. |
| `{$AD.SYNC.API.URL}` | `http://localhost/api_jsonrpc.php` | Set for your environment | Zabbix API endpoint the script calls, for example https://zabbix.example.com/api_jsonrpc.php. |
| `{$AD.SYNC.CREATE.LIMIT}` | `20` | Optional override | Maximum number of Zabbix user groups created in one run. The synchronization runs as a<br>JavaScript preprocessing step, which Zabbix stops after 10 seconds, and every created<br>group costs one API call; the limit keeps a first run over a large container inside<br>that budget. What is left over is created by the following runs, so the estate<br>converges after a few intervals. Set to 0 to create everything in a single run. |
| `{$AD.SYNC.DEBUG}` | `0` | Optional override | Set to 1 to log every API request into the Zabbix server log (level 4, debug). |
| `{$AD.SYNC.DRY_RUN}` | `0` | Optional override | Set to 1 to only report what would be created, without writing anything to Zabbix.<br>Recommended for the first run on a new estate. |
| `{$AD.SYNC.DURATION.MAX.WARN}` | `8000` | Optional override | Run time of the synchronization in milliseconds above which the trigger reports that<br>the script is approaching the 10-second limit of a JavaScript preprocessing step. |
| `{$AD.SYNC.INTERVAL}` | `1h` | Optional override | How often the AD group list is read and the synchronization runs. |
| `{$AD.SYNC.LDAP.ADSIPATH}` | `%OU=ZABBIX_Groups,DC=example,DC=com%` | Set for your environment | ADSI path filter of the container holding the groups to synchronize, used in the WMI<br>query as "ADSIPath like ''<value>''". Keep the leading and trailing % wildcards,<br>for example %OU=MON,OU=Groups,OU=Tier_2,DC=infra,DC=example,DC=cz%. |
| `{$AD.SYNC.LDAP.NAMESPACE}` | `root\directory\ldap` | Optional override | WMI namespace that exposes the directory classes. Only change it in a non-standard environment. |
| `{$AD.SYNC.NODATA}` | `2h` | Optional override | For how long the AD group list or the synchronization result may be missing before the no-data triggers fire. |
| `{$AD.SYNC.ORPHANS.MAX.WARN}` | `0` | Optional override | Number of Zabbix user groups without an AD counterpart that is tolerated before the<br>warning fires. 0 reports every such group. |
| `{$AD.SYNC.ROLE.ADMIN}` | `Super admin role` | Optional override | Name of the role assigned to groups matching {$AD.SYNC.ROLE.ADMIN.MATCHES}. |
| `{$AD.SYNC.ROLE.ADMIN.MATCHES}` | `Admin` | Optional override | Regular expression selecting the groups that get {$AD.SYNC.ROLE.ADMIN}; every other<br>group gets {$AD.SYNC.ROLE.DEFAULT}. It is matched against the Zabbix user group name,<br>prefix included. The value is inserted into the script as is: write a backslash twice<br>(\\d for \d) and do not use an apostrophe. |
| `{$AD.SYNC.ROLE.DEFAULT}` | `User role` | Optional override | Name of the role assigned to every other synchronized group. |
| `{$AD.SYNC.TIMEOUT}` | `10s` | Optional override | Timeout of the WMI query against the directory. Set on the item on purpose: a query<br>over a large container exceeds the 3 seconds an agent allows by default. It takes<br>effect with Zabbix agent 7.0 or newer; older agents keep their own Timeout setting. |
| `{$AD.SYNC.USERDIRECTORY}` | *(empty)* | Set for your environment | Name of the user directory whose provisioning groups are maintained. Leave empty to<br>use the first user directory configured in Zabbix. |
| `{$AD.SYNC.USERGROUP.IGNORE}` | `^(Zabbix administrators\|Guests\|Disabled\|Internal\|No access to the frontend\|Enabled debug mode)$` | Set for your environment | Regular expression of Zabbix user group names that are never reported as missing in<br>AD. The default covers the built-in Zabbix groups; extend it with any group you<br>maintain by hand, for example ^(Zabbix administrators\|Guests\|Disabled\|Internal\|No<br>access to the frontend\|Enabled debug mode\|Local admins)$. An empty value reports<br>every group. The value is inserted into the script as is: write a backslash twice<br>(\\d for \d) and do not use an apostrophe. |
| `{$AD.SYNC.USERGROUP.PREFIX}` | *(empty)* | Set for your environment | Optional prefix for the created Zabbix user group names, for example "AD - ".<br>Empty means the user group is named exactly like the AD group. |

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
