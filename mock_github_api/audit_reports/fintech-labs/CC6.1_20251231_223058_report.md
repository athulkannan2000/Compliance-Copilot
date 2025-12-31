# SOC 2 Compliance Evidence Report

**Control:** CC6.1 - Logical and Physical Access Controls

**Audit Period:** 2025-10-02 to 2025-12-31

**Generated:** 2025-12-31 22:30:58 UTC

**Artifact ID:** `7e723ae0-1241-44db-b81a-2263c71cd872`


## Executive Summary

This report documents compliance evidence for control CC6.1 (Logical and Physical Access Controls).

**Evidence Collection:**
- Collected 4 evidence items from automated sources
- Evidence types: user_list, permission_config, mfa_status, access_log

**Verification Status:**
- 2/4 evidence items passed all automated verification rules
- 2/4 mappings have high confidence ratings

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

- INCOMPLETE: 2
- COMPLETE: 2


### Detailed Verification Results


#### Evidence Item 1

- **Evidence ID:** `fintech-labs-users-001`
- **Status:** INCOMPLETE
- **Verified At:** 2025-12-31 22:30:58

**Rules Passed:** (2)
- ✓ All users must have unique identifiers
- ✓ All users belong to organization domain

**Rules Failed:** (1)
- ✗ No shared accounts exist

**Notes:** Potential shared accounts: sarah_admin

#### Evidence Item 2

- **Evidence ID:** `fintech-labs-mfa-001`
- **Status:** COMPLETE
- **Verified At:** 2025-12-31 22:30:58

**Rules Passed:** (2)
- ✓ 100% of users have MFA enabled
- ✓ MFA enforcement policy exists

**Notes:** All checks passed

#### Evidence Item 3

- **Evidence ID:** `fintech-labs-repos-001`
- **Status:** INCOMPLETE
- **Verified At:** 2025-12-31 22:30:58

**Rules Passed:** (3)
- ✓ Default branch has protection enabled
- ✓ Require pull request reviews before merging
- ✓ Restrict who can push to matching branches

**Notes:** Missing required fields: branch

#### Evidence Item 4

- **Evidence ID:** `fintech-labs-logs-001`
- **Status:** COMPLETE
- **Verified At:** 2025-12-31 22:30:58

**Rules Passed:** (3)
- ✓ Logs exist for audit period
- ✓ Failed login attempts are logged
- ✓ Successful logins show MFA verification

**Notes:** All checks passed


## Control Mapping Analysis


### Mapping 1

- **Evidence ID:** `fintech-labs-users-001`
- **Confidence:** MEDIUM
- **Mapped At:** 2025-12-31 22:30:58

**Analysis:**

FinTech Labs maintains 6 active users with unique identifiers. All users have organizational email addresses. User access management controls are properly implemented.

### Mapping 2

- **Evidence ID:** `fintech-labs-mfa-001`
- **Confidence:** HIGH
- **Mapped At:** 2025-12-31 22:30:58

**Analysis:**

Multi-factor authentication is enforced organization-wide with 100% compliance (6/6 users). Strong authentication controls protect system access.

### Mapping 3

- **Evidence ID:** `fintech-labs-repos-001`
- **Confidence:** MEDIUM
- **Mapped At:** 2025-12-31 22:30:58

**Analysis:**

All 2 repositories have branch protection enabled with code review requirements. Access controls over code assets meet SOC 2 standards.

### Mapping 4

- **Evidence ID:** `fintech-labs-logs-001`
- **Confidence:** HIGH
- **Mapped At:** 2025-12-31 22:30:58

**Analysis:**

Access logs capture 20 user activity events. Logging demonstrates monitoring of system access. Note: Detailed authentication logs require GitHub Enterprise for complete coverage.


## Recommendations


- Address 2 incomplete verification items before audit submission

- Schedule quarterly access reviews and document in structured format

- Enable GitHub audit log (requires Enterprise) for complete authentication tracking

- Maintain this automated collection process for continuous compliance readiness


## Audit Trail


This report was generated automatically by the Compliance Copilot system.

All agent actions are logged and traceable.

Total agent log entries: 1


## Appendix: Agent Execution Log


```
2025-12-31T22:30:58.091723: Mock audit for fintech-labs
```


---

*This report is generated for audit purposes. All evidence and verification results are deterministic and reproducible.*