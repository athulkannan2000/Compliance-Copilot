# SOC 2 Compliance Evidence Report

**Control:** CC6.1 - Logical and Physical Access Controls

**Audit Period:** 2025-10-02 to 2025-12-31

**Generated:** 2025-12-31 19:50:54 UTC

**Artifact ID:** `55577693-59d1-4fb9-8a38-2c43e2074ba8`


## Executive Summary

This report documents compliance evidence for control CC6.1 (Logical and Physical Access Controls).

**Evidence Collection:**
- Collected 4 evidence items from automated sources
- Evidence types: access_log, permission_config, user_list, mfa_status

**Verification Status:**
- 3/4 evidence items passed all automated verification rules
- 3/4 mappings have high confidence ratings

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

- COMPLETE: 3
- INCOMPLETE: 1


### Detailed Verification Results


#### Evidence Item 1

- **Evidence ID:** `demo-001`
- **Status:** COMPLETE
- **Verified At:** 2025-12-31 19:50:54

**Rules Passed:** (3)
- ✓ All users have unique identifiers
- ✓ No shared accounts exist
- ✓ All users belong to organization domain

**Notes:** All checks passed

#### Evidence Item 2

- **Evidence ID:** `demo-002`
- **Status:** COMPLETE
- **Verified At:** 2025-12-31 19:50:54

**Rules Passed:** (2)
- ✓ 100% of users have MFA enabled
- ✓ MFA enforcement policy exists

**Notes:** All checks passed

#### Evidence Item 3

- **Evidence ID:** `demo-003`
- **Status:** COMPLETE
- **Verified At:** 2025-12-31 19:50:54

**Rules Passed:** (3)
- ✓ Default branch has protection enabled
- ✓ Require pull request reviews before merging
- ✓ Restrict who can push to matching branches

**Notes:** All checks passed

#### Evidence Item 4

- **Evidence ID:** `demo-004`
- **Status:** INCOMPLETE
- **Verified At:** 2025-12-31 19:50:54

**Rules Passed:** (1)
- ✓ Logs exist for audit period

**Rules Failed:** (2)
- ✗ Failed login attempts are logged
- ✗ Successful logins show MFA verification

**Notes:** Manual verification required for authentication event details


## Control Mapping Analysis


### Mapping 1

- **Evidence ID:** `demo-001`
- **Confidence:** HIGH
- **Mapped At:** 2025-12-31 19:50:54

**Analysis:**

The organization maintains a user directory with 3 active users, each with unique identifiers and organizational email addresses. No shared or generic accounts were identified, demonstrating proper user access management practices.

### Mapping 2

- **Evidence ID:** `demo-002`
- **Confidence:** HIGH
- **Mapped At:** 2025-12-31 19:50:54

**Analysis:**

Multi-factor authentication is enforced organization-wide with 100% compliance (3/3 users). This demonstrates strong authentication controls protecting system access from unauthorized use.

### Mapping 3

- **Evidence ID:** `demo-003`
- **Confidence:** HIGH
- **Mapped At:** 2025-12-31 19:50:54

**Analysis:**

Repository access controls are properly configured with branch protection on all analyzed repositories (2/2). Protection rules enforce code review requirements (1-2 approvers) and status checks before merging, demonstrating logical access security over code assets.

### Mapping 4

- **Evidence ID:** `demo-004`
- **Confidence:** MEDIUM
- **Mapped At:** 2025-12-31 19:50:54

**Analysis:**

Access logs capture user activity including code commits and pull requests. However, detailed authentication event logging requires GitHub Enterprise audit logs for complete visibility into login attempts and MFA verification. Current evidence provides partial coverage.


## Recommendations


- Address 1 incomplete verification items before audit submission

- Schedule quarterly access reviews and document in structured format

- Enable GitHub audit log (requires Enterprise) for complete authentication tracking

- Maintain this automated collection process for continuous compliance readiness


## Audit Trail


This report was generated automatically by the Compliance Copilot system.

All agent actions are logged and traceable.

Total agent log entries: 5


## Appendix: Agent Execution Log


```
2025-12-31T19:50:54.271871: Demo execution started
2025-12-31T19:50:54.271901: Evidence collection simulated
2025-12-31T19:50:54.271912: Verification completed
2025-12-31T19:50:54.271922: Mapping completed
2025-12-31T19:50:54.271933: Report generation in progress
```


---

*This report is generated for audit purposes. All evidence and verification results are deterministic and reproducible.*