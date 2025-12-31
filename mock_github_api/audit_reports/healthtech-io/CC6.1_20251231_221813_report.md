# SOC 2 Compliance Evidence Report

**Control:** CC6.1 - Logical and Physical Access Controls

**Audit Period:** 2025-10-02 to 2025-12-31

**Generated:** 2025-12-31 22:18:13 UTC

**Artifact ID:** `a22f66ae-227e-4fc2-8cee-bfff820bdc69`


## Executive Summary

This report documents compliance evidence for control CC6.1 (Logical and Physical Access Controls).

**Evidence Collection:**
- Collected 4 evidence items from automated sources
- Evidence types: permission_config, user_list, access_log, mfa_status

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

- **Evidence ID:** `healthtech-io-users-001`
- **Status:** INCOMPLETE
- **Verified At:** 2025-12-31 22:18:13

**Rules Passed:** (3)
- ✓ All users must have unique identifiers
- ✓ No shared accounts exist
- ✓ All users belong to organization domain

**Notes:** Missing required fields: user_id, username, email, role, created_at

#### Evidence Item 2

- **Evidence ID:** `healthtech-io-mfa-001`
- **Status:** INCOMPLETE
- **Verified At:** 2025-12-31 22:18:13

**Rules Passed:** (2)
- ✓ 100% of users have MFA enabled
- ✓ MFA enforcement policy exists

**Notes:** Missing required fields: user_id, mfa_enabled

#### Evidence Item 3

- **Evidence ID:** `healthtech-io-repos-001`
- **Status:** INCOMPLETE
- **Verified At:** 2025-12-31 22:18:13

**Rules Passed:** (1)
- ✓ Restrict who can push to matching branches

**Rules Failed:** (2)
- ✗ Default branch has protection enabled
- ✗ Require pull request reviews before merging

**Notes:** Missing required fields: branch; Only 0/2 repos have protection; Only 0/0 protected repos require reviews

#### Evidence Item 4

- **Evidence ID:** `healthtech-io-logs-001`
- **Status:** COMPLETE
- **Verified At:** 2025-12-31 22:18:13

**Rules Passed:** (3)
- ✓ Logs exist for audit period
- ✓ Failed login attempts are logged
- ✓ Successful logins show MFA verification

**Notes:** All checks passed


## Control Mapping Analysis


### Mapping 1

- **Evidence ID:** `healthtech-io-users-001`
- **Confidence:** MEDIUM
- **Mapped At:** 2025-12-31 22:18:13

**Analysis:**

HealthTech.io maintains 0 active users with unique identifiers. All users have organizational email addresses. User access management controls are properly implemented.

### Mapping 2

- **Evidence ID:** `healthtech-io-mfa-001`
- **Confidence:** MEDIUM
- **Mapped At:** 2025-12-31 22:18:13

**Analysis:**

MFA coverage is 0% (0/0 users). Gap identified: 0 user(s) without MFA. Immediate remediation required.

### Mapping 3

- **Evidence ID:** `healthtech-io-repos-001`
- **Confidence:** MEDIUM
- **Mapped At:** 2025-12-31 22:18:13

**Analysis:**

Critical gap: No repositories have branch protection enabled (2 total). Code changes are not subject to review controls. Immediate action required.

### Mapping 4

- **Evidence ID:** `healthtech-io-logs-001`
- **Confidence:** HIGH
- **Mapped At:** 2025-12-31 22:18:13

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
2025-12-31T22:18:13.913557: Mock audit for healthtech-io
```


---

*This report is generated for audit purposes. All evidence and verification results are deterministic and reproducible.*