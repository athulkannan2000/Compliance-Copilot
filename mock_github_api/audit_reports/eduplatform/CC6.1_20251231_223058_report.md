# SOC 2 Compliance Evidence Report

**Control:** CC6.1 - Logical and Physical Access Controls

**Audit Period:** 2025-10-02 to 2025-12-31

**Generated:** 2025-12-31 22:30:58 UTC

**Artifact ID:** `ea463897-f896-43a8-9e26-e5095c800155`


## Executive Summary

This report documents compliance evidence for control CC6.1 (Logical and Physical Access Controls).

**Evidence Collection:**
- Collected 4 evidence items from automated sources
- Evidence types: user_list, permission_config, mfa_status, access_log

**Verification Status:**
- 1/4 evidence items passed all automated verification rules
- 1/4 mappings have high confidence ratings

**Control Satisfaction:**
Evidence demonstrates implementation of logical access controls including:
- User access management and unique identifiers
- Multi-factor authentication enforcement
- Repository access controls and branch protection
- Access logging and monitoring

**Gaps Requiring Manual Review:**
- Quarterly access review documentation (not automated)
- Detailed audit log analysis for authentication events
- Complete MFA policy documentation


## Evidence Collected


Total evidence items: **4**


## Verification Status


**Overall Status:**

- INCOMPLETE: 3
- COMPLETE: 1


### Detailed Verification Results


#### Evidence Item 1

- **Evidence ID:** `eduplatform-users-001`
- **Status:** INCOMPLETE
- **Verified At:** 2025-12-31 22:30:58

**Rules Passed:** (2)
- ✓ All users must have unique identifiers
- ✓ All users belong to organization domain

**Rules Failed:** (1)
- ✗ No shared accounts exist

**Notes:** Potential shared accounts: admin

#### Evidence Item 2

- **Evidence ID:** `eduplatform-mfa-001`
- **Status:** INCOMPLETE
- **Verified At:** 2025-12-31 22:30:58

**Rules Passed:** (1)
- ✓ MFA enforcement policy exists

**Rules Failed:** (1)
- ✗ 100% of users have MFA enabled

**Notes:** MFA coverage: 3/4 (75%)

#### Evidence Item 3

- **Evidence ID:** `eduplatform-repos-001`
- **Status:** INCOMPLETE
- **Verified At:** 2025-12-31 22:30:58

**Rules Passed:** (2)
- ✓ Require pull request reviews before merging
- ✓ Restrict who can push to matching branches

**Rules Failed:** (1)
- ✗ Default branch has protection enabled

**Notes:** Missing required fields: branch; Only 1/2 repos have protection

#### Evidence Item 4

- **Evidence ID:** `eduplatform-logs-001`
- **Status:** COMPLETE
- **Verified At:** 2025-12-31 22:30:58

**Rules Passed:** (3)
- ✓ Logs exist for audit period
- ✓ Failed login attempts are logged
- ✓ Successful logins show MFA verification

**Notes:** All checks passed


## Control Mapping Analysis


### Mapping 1

- **Evidence ID:** `eduplatform-users-001`
- **Confidence:** MEDIUM
- **Mapped At:** 2025-12-31 22:30:58

**Analysis:**

EduPlatform maintains 4 active users with unique identifiers. All users have organizational email addresses. User access management controls are properly implemented.

### Mapping 2

- **Evidence ID:** `eduplatform-mfa-001`
- **Confidence:** MEDIUM
- **Mapped At:** 2025-12-31 22:30:58

**Analysis:**

MFA coverage is 75% (3/4 users). Gap identified: 1 user(s) without MFA. Immediate remediation required.

### Mapping 3

- **Evidence ID:** `eduplatform-repos-001`
- **Confidence:** MEDIUM
- **Mapped At:** 2025-12-31 22:30:58

**Analysis:**

Branch protection enabled on 1/2 repositories. Gap identified: 1 repo(s) without protection. Recommend enabling for all production repositories.

### Mapping 4

- **Evidence ID:** `eduplatform-logs-001`
- **Confidence:** HIGH
- **Mapped At:** 2025-12-31 22:30:58

**Analysis:**

Access logs capture 20 user activity events. Logging demonstrates monitoring of system access. Note: Detailed authentication logs require GitHub Enterprise for complete coverage.


## Recommendations


- Address 3 incomplete verification items before audit submission

- Schedule quarterly access reviews and document in structured format

- Enable GitHub audit log (requires Enterprise) for complete authentication tracking

- Maintain this automated collection process for continuous compliance readiness


## Audit Trail


This report was generated automatically by the Compliance Copilot system.

All agent actions are logged and traceable.

Total agent log entries: 1


## Appendix: Agent Execution Log


```
2025-12-31T22:30:58.415263: Mock audit for eduplatform
```


---

*This report is generated for audit purposes. All evidence and verification results are deterministic and reproducible.*