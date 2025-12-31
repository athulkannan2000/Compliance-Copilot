# INTEGRATION CATALOG

## Current Integrations (MVP)

### ✅ GitHub
**Status:** Fully Implemented  
**Evidence Types Collected:**
- Organization member list with roles
- User MFA status (2FA enforcement)
- Repository permissions and access controls
- Branch protection rules (PR reviews, status checks)
- Access logs and activity events
- Repository configurations

**API Requirements:**
- GitHub Personal Access Token or OAuth App
- Scopes: `read:org`, `read:user`, `repo` (read-only)

**SOC 2 Controls Supported:**
- CC6.1 (Logical Access Controls)
- CC6.2 (Prior to Issuing Credentials)
- CC7.2 (System Monitoring)

---

## Planned Integrations (Q1 2026)

### 🔄 AWS IAM
**Status:** Planned - Week 5-6  
**Evidence Types:**
- IAM users and groups
- Access policies and permissions
- MFA device status
- Access keys and rotation status
- CloudTrail logs (authentication events)
- Security group configurations
- S3 bucket policies

**API Requirements:**
- AWS Access Key + Secret Key
- Read-only IAM policy

**SOC 2 Controls:**
- CC6.1 (Logical Access)
- CC6.6 (Access Revocation)
- CC7.1 (Threat Detection)

---

### 🔄 Google Workspace
**Status:** Planned - Week 7-8  
**Evidence Types:**
- User directory and organizational units
- 2-Step Verification status per user
- Admin role assignments
- Group memberships
- Login audit logs
- OAuth app permissions
- Device management status

**API Requirements:**
- Google Cloud Service Account
- Admin SDK API access

**SOC 2 Controls:**
- CC6.1 (Logical Access)
- CC6.3 (User Access Removal)
- CC6.7 (Access Review)

---

### 🔄 Okta
**Status:** Planned - Week 9-10  
**Evidence Types:**
- User list with status (active/suspended)
- MFA enrollment and policies
- Application assignments
- Group memberships
- Authentication logs
- Password policies
- Session management settings

**API Requirements:**
- Okta API Token
- Read-only admin permissions

**SOC 2 Controls:**
- CC6.1 (Logical Access)
- CC6.2 (Credential Issuance)
- CC6.6 (Access Termination)

---

## Future Integrations (Q2 2026)

### Azure Active Directory
**Evidence Types:**
- User and group directory
- MFA status and policies
- Role-based access control (RBAC)
- Conditional access policies
- Sign-in logs
- Application permissions

**SOC 2 Controls:** CC6.1, CC6.2, CC6.7

---

### Slack
**Evidence Types:**
- Workspace member list
- Guest access policies
- Data retention settings
- Audit logs (access events)
- External sharing settings

**SOC 2 Controls:** CC6.1, CC6.8

---

### Jira / Confluence
**Evidence Types:**
- User list and permissions
- Project access controls
- Group memberships
- Audit logs
- Admin actions

**SOC 2 Controls:** CC6.1, CC6.7

---

### GitLab
**Evidence Types:**
- Member list and roles
- Repository permissions
- Branch protection rules
- Merge request approval settings
- Audit events

**SOC 2 Controls:** CC6.1, CC7.2

---

### Bitbucket
**Evidence Types:**
- User and group management
- Repository permissions
- Branch permissions
- Pull request settings
- Audit logs

**SOC 2 Controls:** CC6.1, CC7.2

---

### PagerDuty
**Evidence Types:**
- User list and roles
- On-call schedules
- Escalation policies
- Incident response logs
- Integration configurations

**SOC 2 Controls:** CC7.3, CC7.4, A1.2

---

### Datadog / Splunk / CloudWatch
**Evidence Types:**
- Log retention policies
- Alert configurations
- Access logs
- Monitoring dashboards
- Incident detection rules

**SOC 2 Controls:** CC7.2, CC7.3

---

### 1Password / LastPass (Enterprise)
**Evidence Types:**
- User access and vaults
- Password policies
- Shared credential access
- Audit logs
- MFA enforcement

**SOC 2 Controls:** CC6.1, CC6.8

---

### Salesforce
**Evidence Types:**
- User list and profiles
- Permission sets
- Sharing rules
- Login history
- Field-level security

**SOC 2 Controls:** CC6.1, CC6.7

---

### Zendesk
**Evidence Types:**
- Agent list and roles
- Access restrictions
- Audit logs
- Data retention settings
- Support ticket encryption

**SOC 2 Controls:** CC6.1, PI1.4

---

### Docker Hub / Container Registry
**Evidence Types:**
- Repository access controls
- Image scanning results
- Webhook configurations
- Audit logs

**SOC 2 Controls:** CC8.1 (Change Management)

---

### Terraform Cloud / GitHub Actions
**Evidence Types:**
- Workflow configurations
- Secret management
- Approval requirements
- Deployment logs
- Access controls

**SOC 2 Controls:** CC8.1, CC8.2

---

## Integration Architecture

### Connector Pattern
```python
class BaseCollector:
    def __init__(self, credentials):
        self.credentials = credentials
        self.api_client = self._init_client()
    
    def collect_user_list(self) -> EvidenceItem:
        """Must implement"""
        pass
    
    def collect_mfa_status(self) -> EvidenceItem:
        """Must implement"""
        pass
    
    def collect_permissions(self) -> EvidenceItem:
        """Must implement"""
        pass
    
    def collect_access_logs(self) -> EvidenceItem:
        """Must implement"""
        pass
```

### Adding New Integration
1. Create collector class (e.g., `AWSCollector`)
2. Implement required methods
3. Register with agent: `agent.register_collector("aws", aws_collector)`
4. Map evidence types to SOC 2 controls
5. Add verification rules

---

## Evidence Type Coverage by Integration

| Evidence Type | GitHub | AWS | Google | Okta | Azure |
|--------------|--------|-----|--------|------|-------|
| User List | ✅ | 🔄 | 🔄 | 🔄 | 🔄 |
| MFA Status | ✅ | 🔄 | 🔄 | 🔄 | 🔄 |
| Permissions | ✅ | 🔄 | 🔄 | 🔄 | 🔄 |
| Access Logs | ✅ | 🔄 | 🔄 | 🔄 | 🔄 |
| Policy Config | ✅ | 🔄 | 🔄 | 🔄 | 🔄 |

✅ = Implemented  
🔄 = Planned  
⏳ = Future  

---

## SOC 2 Control Coverage

### CC6.1 - Logical Access
- GitHub ✅
- AWS IAM 🔄
- Google Workspace 🔄
- Okta 🔄
- Azure AD 🔄

### CC6.2 - Credential Issuance
- Okta 🔄
- Azure AD 🔄
- Google Workspace 🔄

### CC6.6 - Access Termination
- AWS IAM 🔄
- Okta 🔄
- Google Workspace 🔄

### CC6.7 - Access Reviews
- Google Workspace 🔄
- Azure AD 🔄
- Jira 🔄

### CC7.2 - System Monitoring
- GitHub ✅
- Datadog 🔄
- CloudWatch 🔄
- Splunk 🔄

### CC8.1 - Change Management
- GitHub ✅
- GitLab 🔄
- Terraform Cloud 🔄

---

## Integration Priorities

### Phase 1 (MVP - Complete)
- [x] GitHub

### Phase 2 (Weeks 5-10)
- [ ] AWS IAM
- [ ] Google Workspace
- [ ] Okta

### Phase 3 (Weeks 11-16)
- [ ] Azure AD
- [ ] Slack
- [ ] Jira

### Phase 4 (Weeks 17-24)
- [ ] GitLab
- [ ] PagerDuty
- [ ] Datadog
- [ ] 1Password

---

## Custom Integration Requests

**Have a specific tool you need?**

We can build custom integrations for enterprise customers. Contact us at integrations@compliancecopilot.ai

**Requirements:**
- API documentation available
- Read-only access sufficient
- Audit/compliance use case
- 5+ customers requesting it

**Typical timeline:** 2-4 weeks per integration

---

## Integration Security

### All Integrations Follow:
- ✅ Read-only access (no write permissions)
- ✅ Least-privilege API tokens
- ✅ Encrypted credential storage
- ✅ No data transmission outside customer environment
- ✅ Audit logging of all API calls
- ✅ Automatic token rotation support

### Customer Control:
- You manage all credentials
- You can revoke access anytime
- Evidence stays in your infrastructure
- No vendor lock-in

---

## API Rate Limits

| Service | Rate Limit | Our Usage | Safe? |
|---------|-----------|-----------|-------|
| GitHub | 5,000/hour | ~50/run | ✅ |
| AWS IAM | 5,000/hour | ~100/run | ✅ |
| Google Workspace | 100/user/second | ~10/run | ✅ |
| Okta | 1,000/min | ~50/run | ✅ |

All integrations include automatic rate limit handling with exponential backoff.

---

## Documentation per Integration

Each integration includes:
- Setup guide (5-10 minutes)
- Required permissions list
- API token creation steps
- Troubleshooting common issues
- Sample evidence output
- Verification rules explained

See `/docs/integrations/[tool-name].md` for details.
