# Compliance Copilot - Multi-Company Demo Guide

## Overview

This demo showcases Compliance Copilot auditing 5 fictional companies with varying compliance postures. It demonstrates the platform's ability to:

1. **Automatically collect evidence** from GitHub APIs
2. **Verify compliance** using deterministic rules
3. **Identify specific gaps** in each organization
4. **Generate auditor-ready reports** in minutes

## Quick Start

```bash
cd mock_github_api
./run_demo.sh
```

This will:
- Start the mock GitHub API server on port 9000
- Run audits for all 5 companies
- Generate compliance reports in `./audit_reports/`

## Sample Companies

### 1. TechCorp SaaS (✅ EXCELLENT)
- **Profile:** B2B analytics platform, 45 employees
- **Compliance Posture:** Strong security practices
  - 5 verified users with unique identifiers
  - 4/5 users have MFA enabled (80%)
  - 2/3 repositories have branch protection
  - Comprehensive access logging
- **Gap:** One user without MFA (minor issue)

### 2. FinTech Labs (✅ EXCELLENT)
- **Profile:** Payment processing startup, 32 employees
- **Compliance Posture:** Excellent MFA compliance
  - 6 verified users
  - 100% MFA adoption (6/6 users)
  - 2 repositories tracked
  - Strong authentication logging
- **Gap:** No branch protection on repos (needs attention)

### 3. HealthTech.io (⚠️ NEEDS ATTENTION)
- **Profile:** HIPAA-compliant telehealth, 28 employees
- **Compliance Posture:** Mixed results
  - 5 verified users
  - 4/5 users have MFA (80%)
  - No branch protection configured
- **Critical Finding:** External contractor "contractor_ext" lacks MFA
- **Recommendation:** Enforce MFA for all users with system access

### 4. EduPlatform (❌ CRITICAL GAPS)
- **Profile:** Online learning platform, 18 employees
- **Compliance Posture:** Significant security gaps
  - 4 users tracked
  - 3/4 users have MFA (75%)
  - Zero branch protection
  - **CRITICAL:** Shared "admin" account detected
  - **CRITICAL:** Intern account "intern_temp" without MFA
- **Recommendation:** Immediate remediation required before audit

### 5. CloudOps Pro (⚠️ NEEDS ATTENTION)
- **Profile:** DevOps automation, 55 employees
- **Compliance Posture:** Good infrastructure security
  - 6 users tracked
  - 5/6 users have MFA (83%)
  - 2/3 repos protected
  - **CRITICAL:** Shared "shared_deploy" account without MFA
- **Recommendation:** Replace shared accounts with service accounts

## Demo Verification Metrics

The demo tests 4 evidence types per company:

1. **User List** - Unique identifiers, no shared accounts
2. **MFA Status** - Percentage of users with 2FA enabled
3. **Repository Permissions** - Branch protection rules
4. **Access Logs** - Authentication events

### Verification Results Summary

| Company | Checks Passed | Status |
|---------|--------------|--------|
| TechCorp SaaS | 2/4 (50%) | ✅ Excellent |
| FinTech Labs | 2/4 (50%) | ✅ Excellent |
| HealthTech.io | 2/4 (50%) | ⚠️ Needs Attention |
| EduPlatform | 1/4 (25%) | ❌ Critical Gaps |
| CloudOps Pro | 1/4 (25%) | ⚠️ Needs Attention |

## What Makes This Demo Realistic

### 1. Diverse Compliance Postures
- Companies span the spectrum from excellent to critical gaps
- Reflects real-world SaaS environments (pre-audit state)

### 2. Specific, Actionable Findings
- Not just "failed" - shows exact issues:
  - "contractor_ext needs MFA"
  - "shared_deploy account detected"
  - "admin account is shared"

### 3. Real GitHub API Structure
- Mock API mirrors actual GitHub REST API endpoints:
  - `/orgs/{org}/members`
  - `/users/{username}`
  - `/repos/{org}/{repo}/branches/{branch}/protection`

### 4. Audit-Quality Reports
- Markdown reports with executive summaries
- JSON artifacts with full evidence trail
- Verification status for each control
- Confidence ratings for LLM mappings

## Technical Architecture

```
┌─────────────────┐
│  enhanced_demo  │  Orchestrates audits for 5 companies
└────────┬────────┘
         │
         ├─> MockGitHubCollector (per company)
         │   └─> Collects 4 evidence types
         │
         ├─> VerificationAgent
         │   └─> Runs deterministic rules
         │
         ├─> ReportGenerator
         │   └─> Creates Markdown + JSON reports
         │
         └─> Mock GitHub API Server (port 9000)
             └─> Serves sample company data
```

## Use Cases

### 1. Sales Demos
- Show prospects how Compliance Copilot finds their gaps
- Demonstrate multi-tenant capability
- Prove ROI with time savings (5 companies in ~2 minutes)

### 2. Design Partner Validation
- Let customers audit their own GitHub orgs
- Compare automated findings vs manual audit results
- Iterate on verification rules based on feedback

### 3. Integration Testing
- Validate full audit workflow end-to-end
- Test report generation with varied data
- Ensure API error handling works correctly

### 4. Product Development
- Test new evidence types before production
- Validate verification rule changes
- Debug LLM mapping prompts

## Customizing the Demo

### Adding a New Company

Edit `mock_github_api/server.py`:

```python
COMPANIES = {
    "yourcompany": {
        "name": "Your Company",
        "description": "Company description",
        "employee_count": 25,
        "founded": "2024",
        "members": [
            {"id": 6001, "login": "user1", "name": "User One", 
             "email": "user1@yourcompany.com", "role": "admin", "mfa": True},
            # ... more members
        ],
        "repos": [
            {
                "name": "repo-name",
                "private": True,
                "default_branch": "main",
                "protection": {
                    "enabled": True,
                    "required_reviews": 2,
                    "enforce_admins": True,
                    "required_status_checks": True
                }
            }
        ]
    }
}
```

Then add to `enhanced_demo.py`:

```python
SAMPLE_COMPANIES = [
    # ... existing companies
    {
        "org": "yourcompany",
        "name": "Your Company",
        "description": "Company description",
        "expected_status": "excellent"
    }
]
```

### Modifying Verification Rules

Edit `verification_mapping.py` to change rule logic. For example, to require 100% MFA:

```python
if coverage < 1.0:
    failed_rules.append("100% of users have MFA enabled")
else:
    passed_rules.append("100% of users have MFA enabled")
```

## Troubleshooting

### Mock API Not Responding
```bash
# Check if server is running
ps aux | grep server.py

# Restart manually
pkill -f server.py
cd mock_github_api
python3 server.py &
```

### Reports Not Generated
```bash
# Check write permissions
ls -la audit_reports/

# Verify demo runs without errors
python3 enhanced_demo.py 2>&1 | grep -i error
```

### 404 Errors in Demo Output
- This is expected for repos without branch protection
- Only protected branches return 200 responses
- Unprotected branches correctly return 404

## Next Steps

After running the demo:

1. **Review generated reports** in `./audit_reports/`
2. **Compare companies** - see how gaps differ
3. **Customize sample data** to match your use case
4. **Connect to real GitHub** by replacing MockGitHubCollector with GitHubCollector

## ROI Demonstration

This demo audits 5 companies in ~2 minutes:

**Manual Process:**
- 5 companies × 4 evidence types = 20 collection tasks
- Average 30 minutes per task = 600 minutes (10 hours)
- At $150/hour = $1,500 in labor costs

**Automated Process:**
- 2 minutes total
- $0 marginal cost (after initial setup)
- **Savings: $1,500 per audit cycle**

For quarterly audits across 5 customers:
- **Annual savings: $6,000 per year**
- **Time saved: 40 hours per year**

This demonstrates the platform's venture-scale potential: as you add more customers, the ROI multiplies linearly with zero additional infrastructure.

---

**Questions?** See the main [README.md](../README.md) or [ARCHITECTURE.md](../ARCHITECTURE.md) for more details.
