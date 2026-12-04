<!-- INITMAX HEADER:BEGIN -->
<div align="center">

<h1>Zabbix LinkedIn Followers Template</h1>

<!-- INITMAX AUTHOR:BEGIN -->
<p>
    developed and maintained by
    <a href="https://www.initmax.com"><img alt="initMAX" src="./.readme/logo/initmax-logo-framed.svg" height="22" valign="middle"></a>
    and community
</p>
<!-- INITMAX AUTHOR:END -->

<!-- INITMAX SUMMARY:BEGIN -->
<p><strong>Monitor LinkedIn company follower count without API access</strong></p>
<!-- INITMAX SUMMARY:END -->

<!-- INITMAX BADGES:BEGIN -->

<!-- INITMAX BADGES:END -->

<p><a href="#description"><strong>Description</strong></a> &nbsp;·&nbsp; <a href="#requirements"><strong>Requirements</strong></a> &nbsp;·&nbsp; <a href="#setup"><strong>Setup</strong></a> &nbsp;·&nbsp; <a href="#manual-configuration"><strong>Manual configuration</strong></a> &nbsp;·&nbsp; <a href="https://github.com/initMAX"><strong>Projects</strong></a> &nbsp;·&nbsp; <a href="#about-initmax"><strong>About initMAX</strong></a></p>

<!-- INITMAX HERO:BEGIN -->

<!-- INITMAX HERO:END -->

</div>
<!-- INITMAX HEADER:END -->

---

<!-- *********************************************************************************************************************************** -->
<!-- *** BODY ************************************************************************************************************************** -->
<!-- *********************************************************************************************************************************** -->
## Description
This template retrieves the follower count for a LinkedIn company page using a public endpoint.
It avoids the LinkedIn API and uses a small JavaScript request + preprocessing.

## Requirements
- Zabbix 5.2 or higher
- Outbound HTTPS access to `www.linkedin.com`

## Setup
1. Download and import template (valid for your Zabbix version)
   - [5.2](./5.2/Followers-LinkedIn-520.yaml)
   - [5.4](./5.4/Followers-LinkedIn-540.yaml)
2. Link the template to a host
3. Set macros for your company

### Macros used
<!-- INITMAX MACROS:BEGIN -->

Set environment-specific values on the host; keep the exported defaults for optional thresholds unless your monitoring policy requires a change. Time suffixes such as `m`, `h` and `d` denote Zabbix time periods. Empty values and placeholders are shown explicitly; non-empty credential samples must be replaced with host secrets. Values below come from the shipped export, not from a configured host.

| Macro | Export default | Configuration | Meaning and effect |
|---|---|---|---|
| `{$LINKEDIN.COMPANY.ID}` | `76503092` | Optional override | Numeric LinkedIn company identifier used by the follower-count request. Example: `123456`. |
| `{$LINKEDIN.COMPANY.M.GRACE}` | `1h` | Optional override | Recovery/evaluation grace period used by the follower milestone triggers; it does not change the follower polling interval. Example: `12h`. |
| `{$LINKEDIN.COMPANY.M1}` | `100` | Optional override | First milestone value Example: `1000`. |
| `{$LINKEDIN.COMPANY.M2}` | `500` | Optional override | Second milestone value Example: `5000`. |
| `{$LINKEDIN.COMPANY.M3}` | `1000` | Optional override | Third milestone value Example: `10000`. |
| `{$LINKEDIN.COMPANY.NAME}` | `initMAX` | Optional override | Company display name used in item and trigger names. Example: `Example Inc`. |
| `{$LINKEDIN.COMPANY.URL}` | `https://www.linkedin.com/company/initmax` | Set for your environment | Company URL Example: `https://www.linkedin.com/company/example`. |

<!-- INITMAX MACROS:END -->

## Manual configuration
Use this only if you want to build the item yourself.

### 1. Get a company ID
LinkedIn company ID can be found in the admin URL. Example:
`https://www.linkedin.com/company/0000/admin/` -> ID is `0000`.

![Company ID](./images/companyid.png "Company ID")

### 2. Create a host
Create a basic host (any group).

![Host creation](./images/host.png "Host creation")

### 3. Create the item
- **Name:** LinkedIn: `<company>` page followers count
- **Type:** Script
- **Key:** `linkedin.follower.count.[<company>]`
- **Update interval:** 15m

**Script for Zabbix 5.2:**
```javascript
params = JSON.parse(value)

var request = new CurlHttpRequest();
return request.Get("https://www.linkedin.com/pages-extensions/FollowCompany?id=" + params.companyId + "&counter=bottom");
```

**Script for Zabbix 5.4 and higher:**
```javascript
params = JSON.parse(value)

var request = new HttpRequest();
return request.get("https://www.linkedin.com/pages-extensions/FollowCompany?id=" + params.companyId + "&counter=bottom");
```

**Parameters:**
| Name | Value |
|------|-------|
| `companyId` | `<Company ID>` |

![Item creation](./images/item.png "Item creation")

### 4. Add preprocessing
| Name | Parameters |
|------|------------|
| Regular expression | `follower-count">(\S+)<` -> `\1` |
| Replace | `,` -> (empty) |

![Preprocessing](./images/preprocessing.png "Preprocessing")

### 5. Test the item

![Item test](./images/test.png "Item test")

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
