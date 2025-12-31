# Mock GitHub API Server

Simulates GitHub API for realistic compliance demos without requiring real credentials.

## Features

- **5 Sample Companies** with realistic data
- **Full GitHub API simulation** (members, repos, branch protection, events)
- **Varied compliance postures** (excellent, good, needs work)
- **Instant startup** - no configuration needed

## Sample Companies

1. **TechCorp SaaS** - B2B analytics, 45 employees ✅ Excellent compliance
2. **FinTech Labs** - Payments, 32 employees ✅ Excellent compliance  
3. **HealthTech.io** - Telehealth, 28 employees ⚠️ Some issues
4. **EduPlatform** - EdTech, 18 employees ❌ Multiple gaps
5. **CloudOps Pro** - DevOps, 55 employees ⚠️ Some issues

**For detailed company profiles and demo guidance, see [DEMO_GUIDE.md](./DEMO_GUIDE.md)**

## Quick Start

### Option 1: Automated (Recommended)

```bash
cd mock_github_api
./run_demo.sh
```

This starts the API server and runs the full demo automatically.

### Option 2: Manual Control

#### 1. Start Mock API Server

```bash
cd mock_github_api
python3 server.py
```

Server runs on `http://localhost:9000`

#### 2. Run Enhanced Demo (in another terminal)

```bash
cd mock_github_api
python3 enhanced_demo.py
```

This will:
- Audit all 5 companies
- Generate compliance reports for each
- Show summary across organizations
- Demonstrate gap identification

## API Endpoints

```bash
# List organization members
GET http://localhost:9000/orgs/{org}/members

# Get user details
GET http://localhost:9000/users/{username}

# List repositories
GET http://localhost:9000/orgs/{org}/repos

# Get branch protection
GET http://localhost:9000/repos/{org}/{repo}/branches/{branch}/protection

# Get events (access logs)
GET http://localhost:9000/orgs/{org}/events
```

## Organization Names

- `techcorp`
- `fintech-labs`
- `healthtech-io`
- `eduplatform`
- `cloudops-pro`

## Testing Individual Companies

```bash
# Test API manually
curl http://localhost:9000/orgs/techcorp/members
curl http://localhost:9000/orgs/fintech-labs/repos
```

## Output

Reports saved to: `audit_reports/{org-name}/`

Each report includes:
- Evidence collected
- Verification results  
- Control mappings
- Recommendations
- Full audit trail

## Compliance Scenarios

### TechCorp (✅ Excellent)
- All users have MFA
- All repos have branch protection
- 2+ reviewers required
- No shared accounts

### FinTech Labs (✅ Excellent)
- 100% MFA coverage
- Strong branch protection
- Multiple admins with MFA
- No gaps identified

### HealthTech.io (⚠️ Needs Work)
- External contractor without MFA
- Otherwise good posture
- Quick fix available

### EduPlatform (❌ Critical Gaps)
- Multiple users without MFA
- No branch protection on key repos
- Shared "admin" account exists
- Requires immediate attention

### CloudOps Pro (⚠️ Some Issues)
- Shared deployment account (no MFA)
- Some repos unprotected
- Otherwise strong controls

## Why This Demo?

Shows how Compliance Copilot:
1. **Identifies gaps** across organizations
2. **Provides specific findings** (not generic)
3. **Scales to multiple companies** efficiently
4. **Generates audit-ready reports** automatically

Perfect for:
- Sales demos
- Design partner validation
- Integration testing
- Feature development
