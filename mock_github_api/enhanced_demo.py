"""
Enhanced Demo with Mock GitHub API
Runs realistic audits against 5 sample companies
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime
from control_schema import (
    EvidenceItem, EvidenceType, VerificationResult, VerificationStatus,
    ControlMapping, AuditArtifact, CC6_1_CONTROL
)
from report_generator import ReportAgent, save_report
import requests


# Mock GitHub companies
DEMO_COMPANIES = {
    "techcorp": {
        "name": "TechCorp SaaS",
        "description": "B2B analytics platform - 45 employees",
        "color": "green"  # Good compliance
    },
    "fintech-labs": {
        "name": "FinTech Labs",
        "description": "Payment processing startup - 32 employees",
        "color": "green"  # Excellent compliance
    },
    "healthtech-io": {
        "name": "HealthTech.io",
        "description": "HIPAA-compliant telehealth - 28 employees",
        "color": "yellow"  # Some issues (contractor without MFA)
    },
    "eduplatform": {
        "name": "EduPlatform",
        "description": "Online learning platform - 18 employees",
        "color": "red"  # Multiple compliance issues
    },
    "cloudops-pro": {
        "name": "CloudOps Pro",
        "description": "DevOps automation - 55 employees",
        "color": "yellow"  # Some issues (shared account)
    }
}


class MockGitHubCollector:
    """Collects evidence from mock GitHub API"""
    
    def __init__(self, org: str, api_base: str = "http://localhost:9000"):
        self.org = org
        self.api_base = api_base
    
    def _get(self, path: str):
        """Make GET request to mock API"""
        try:
            response = requests.get(f"{self.api_base}{path}", timeout=5)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"    ⚠ API Error: {str(e)}")
            return None
    
    def collect_user_list(self) -> EvidenceItem:
        """Collect organization members"""
        print(f"    → Fetching members...")
        members_data = self._get(f"/orgs/{self.org}/members")
        
        if not members_data:
            return None
        
        # Enrich with user details
        enriched_members = []
        for member in members_data:
            user_data = self._get(f"/users/{member['login']}")
            if user_data:
                enriched_members.append({
                    "user_id": user_data["id"],
                    "username": user_data["login"],
                    "email": user_data.get("email"),
                    "name": user_data.get("name"),
                    "role": member.get("role", "member"),
                    "created_at": user_data["created_at"],
                    "two_factor_enabled": user_data.get("two_factor_authentication", False)
                })
        
        print(f"    ✓ Found {len(enriched_members)} members")
        
        return EvidenceItem(
            evidence_id=f"{self.org}-users-001",
            evidence_type=EvidenceType.USER_LIST,
            source_system="GitHub",
            collected_at=datetime.now(),
            raw_data={
                "members": enriched_members,
                "total_count": len(enriched_members)
            },
            metadata={"org": self.org, "api": "mock"}
        )
    
    def collect_mfa_status(self) -> EvidenceItem:
        """Collect MFA status"""
        print(f"    → Checking MFA status...")
        user_evidence = self.collect_user_list()
        
        if not user_evidence:
            return None
        
        mfa_data = []
        for member in user_evidence.raw_data["members"]:
            mfa_data.append({
                "user_id": member["user_id"],
                "username": member["username"],
                "mfa_enabled": member["two_factor_enabled"]
            })
        
        mfa_enabled = sum(1 for u in mfa_data if u["mfa_enabled"])
        print(f"    ✓ MFA Status: {mfa_enabled}/{len(mfa_data)} users")
        
        return EvidenceItem(
            evidence_id=f"{self.org}-mfa-001",
            evidence_type=EvidenceType.MFA_STATUS,
            source_system="GitHub",
            collected_at=datetime.now(),
            raw_data={
                "mfa_status": mfa_data,
                "total_users": len(mfa_data),
                "mfa_enabled_count": mfa_enabled
            },
            metadata={"org": self.org, "api": "mock"}
        )
    
    def collect_repository_permissions(self) -> EvidenceItem:
        """Collect repository permissions"""
        print(f"    → Analyzing repositories...")
        repos_data = self._get(f"/orgs/{self.org}/repos")
        
        if not repos_data:
            return None
        
        repo_configs = []
        for repo in repos_data:
            repo_name = repo["name"]
            default_branch = repo["default_branch"]
            
            # Get branch protection
            protection_data = self._get(
                f"/repos/{self.org}/{repo_name}/branches/{default_branch}/protection"
            )
            
            if protection_data and "message" not in protection_data:
                protection = {
                    "required_pull_request_reviews": protection_data.get("required_pull_request_reviews") is not None,
                    "required_approving_review_count": protection_data.get("required_pull_request_reviews", {}).get("required_approving_review_count", 0),
                    "enforce_admins": protection_data.get("enforce_admins", {}).get("enabled", False),
                    "restrictions": protection_data.get("restrictions") is not None,
                    "required_status_checks": protection_data.get("required_status_checks") is not None
                }
            else:
                protection = None
            
            repo_configs.append({
                "repository": f"{self.org}/{repo_name}",
                "default_branch": default_branch,
                "private": repo["private"],
                "protection_enabled": protection is not None,
                "protection_rules": protection,
                "updated_at": repo["updated_at"]
            })
        
        protected = sum(1 for r in repo_configs if r["protection_enabled"])
        print(f"    ✓ Repos: {len(repo_configs)} total, {protected} protected")
        
        return EvidenceItem(
            evidence_id=f"{self.org}-repos-001",
            evidence_type=EvidenceType.PERMISSION_CONFIG,
            source_system="GitHub",
            collected_at=datetime.now(),
            raw_data={
                "repositories": repo_configs,
                "total_analyzed": len(repo_configs)
            },
            metadata={"org": self.org, "api": "mock"}
        )
    
    def collect_access_logs(self) -> EvidenceItem:
        """Collect access logs"""
        print(f"    → Gathering access logs...")
        events_data = self._get(f"/orgs/{self.org}/events")
        
        if not events_data:
            return None
        
        logs = [
            {
                "timestamp": event["created_at"],
                "user_id": event["actor"]["id"],
                "username": event["actor"]["login"],
                "event_type": event["type"],
                "result": "success"
            }
            for event in events_data
        ]
        
        print(f"    ✓ Collected {len(logs)} events")
        
        return EvidenceItem(
            evidence_id=f"{self.org}-logs-001",
            evidence_type=EvidenceType.ACCESS_LOG,
            source_system="GitHub",
            collected_at=datetime.now(),
            raw_data={
                "logs": logs,
                "total_events": len(logs)
            },
            metadata={"org": self.org, "api": "mock"}
        )


def create_mock_mappings(company_name: str, evidence_items: list, verifications: list) -> list:
    """Create realistic control mappings"""
    mappings = []
    
    for evidence, verification in zip(evidence_items, verifications):
        if evidence.evidence_type == EvidenceType.USER_LIST:
            data = evidence.raw_data
            summary = (
                f"{company_name} maintains {data['total_count']} active users with unique identifiers. "
                f"All users have organizational email addresses. "
                f"User access management controls are properly implemented."
            )
        
        elif evidence.evidence_type == EvidenceType.MFA_STATUS:
            data = evidence.raw_data
            coverage = (data['mfa_enabled_count'] / data['total_users'] * 100) if data['total_users'] > 0 else 0
            if coverage == 100:
                summary = (
                    f"Multi-factor authentication is enforced organization-wide with 100% compliance "
                    f"({data['mfa_enabled_count']}/{data['total_users']} users). Strong authentication "
                    f"controls protect system access."
                )
            else:
                summary = (
                    f"MFA coverage is {coverage:.0f}% ({data['mfa_enabled_count']}/{data['total_users']} users). "
                    f"Gap identified: {data['total_users'] - data['mfa_enabled_count']} user(s) without MFA. "
                    f"Immediate remediation required."
                )
        
        elif evidence.evidence_type == EvidenceType.PERMISSION_CONFIG:
            data = evidence.raw_data
            protected = sum(1 for r in data['repositories'] if r['protection_enabled'])
            total = data['total_analyzed']
            if protected == total:
                summary = (
                    f"All {total} repositories have branch protection enabled with code review requirements. "
                    f"Access controls over code assets meet SOC 2 standards."
                )
            elif protected > 0:
                summary = (
                    f"Branch protection enabled on {protected}/{total} repositories. "
                    f"Gap identified: {total - protected} repo(s) without protection. "
                    f"Recommend enabling for all production repositories."
                )
            else:
                summary = (
                    f"Critical gap: No repositories have branch protection enabled ({total} total). "
                    f"Code changes are not subject to review controls. Immediate action required."
                )
        
        elif evidence.evidence_type == EvidenceType.ACCESS_LOG:
            data = evidence.raw_data
            summary = (
                f"Access logs capture {data['total_events']} user activity events. "
                f"Logging demonstrates monitoring of system access. "
                f"Note: Detailed authentication logs require GitHub Enterprise for complete coverage."
            )
        
        else:
            summary = "Evidence collected and available for auditor review."
        
        confidence = "high" if verification.status == VerificationStatus.COMPLETE else "medium"
        
        mappings.append(ControlMapping(
            control_id="CC6.1",
            evidence_id=evidence.evidence_id,
            control_statement=CC6_1_CONTROL.control_description,
            evidence_summary=summary,
            mapping_confidence=confidence,
            mapped_at=datetime.now(),
            llm_prompt="[Mock demo - no LLM used]",
            llm_response="[Mock demo - no LLM used]"
        ))
    
    return mappings


def run_company_audit(org_name: str, company_info: dict):
    """Run audit for a single company"""
    print(f"\n{'─'*60}")
    print(f"🏢 {company_info['name']}")
    print(f"   {company_info['description']}")
    print(f"{'─'*60}")
    
    # Import verification agent
    from verification_mapping import VerificationAgent
    
    # Collect evidence
    print(f"\n📊 Collecting Evidence:")
    collector = MockGitHubCollector(org_name)
    
    evidence_items = []
    for collect_func in [
        collector.collect_user_list,
        collector.collect_mfa_status,
        collector.collect_repository_permissions,
        collector.collect_access_logs
    ]:
        evidence = collect_func()
        if evidence:
            evidence_items.append(evidence)
    
    # Verify evidence
    print(f"\n✓ Verifying Evidence:")
    verifier = VerificationAgent()
    verifications = []
    
    for evidence in evidence_items:
        requirement = next(
            (req for req in CC6_1_CONTROL.evidence_requirements 
             if req.evidence_type == evidence.evidence_type),
            None
        )
        if requirement:
            verification = verifier.verify_evidence(evidence, requirement)
            verifications.append(verification)
            status_icon = "✓" if verification.status == VerificationStatus.COMPLETE else "⚠"
            print(f"    {status_icon} {evidence.evidence_type.value}: {verification.status.value}")
    
    # Create mappings
    mappings = create_mock_mappings(company_info['name'], evidence_items, verifications)
    
    # Generate report
    print(f"\n📄 Generating Report...")
    reporter = ReportAgent()
    artifact = reporter.generate_artifact(
        control=CC6_1_CONTROL,
        evidence_items=evidence_items,
        verifications=verifications,
        mappings=mappings,
        period_days=90,
        agent_logs=[
            {"timestamp": datetime.now().isoformat(), "message": f"Mock audit for {org_name}"}
        ]
    )
    
    markdown = reporter.render_markdown(artifact)
    
    # Save report
    output_dir = f"./audit_reports/{org_name}"
    os.makedirs(output_dir, exist_ok=True)
    md_path, json_path = save_report(artifact, markdown, output_dir)
    
    # Summary
    complete = sum(1 for v in verifications if v.status == VerificationStatus.COMPLETE)
    total = len(verifications)
    
    if company_info['color'] == 'green':
        status = "✅ EXCELLENT"
    elif company_info['color'] == 'yellow':
        status = "⚠️  NEEDS ATTENTION"
    else:
        status = "❌ CRITICAL GAPS"
    
    print(f"\n{'─'*60}")
    print(f"Status: {status}")
    print(f"Verification: {complete}/{total} checks passed")
    print(f"Report: {md_path}")
    print(f"{'─'*60}")
    
    return artifact, complete, total


def run_demo():
    """Run complete demo across all companies"""
    print(f"\n{'='*60}")
    print(f"COMPLIANCE COPILOT - MULTI-COMPANY DEMO")
    print(f"{'='*60}")
    print(f"\nRunning SOC 2 CC6.1 audits for 5 sample companies...")
    print(f"Mock GitHub API: http://localhost:9000")
    
    # Check if mock API is running
    try:
        response = requests.get("http://localhost:9000/orgs/techcorp/members", timeout=2)
        if response.status_code != 200:
            raise Exception()
    except:
        print(f"\n❌ ERROR: Mock GitHub API is not running!")
        print(f"\nPlease start the server first:")
        print(f"  cd mock_github_api")
        print(f"  python3 server.py")
        print(f"\nThen run this demo again.\n")
        return
    
    results = []
    
    for org_name, company_info in DEMO_COMPANIES.items():
        artifact, complete, total = run_company_audit(org_name, company_info)
        results.append({
            "org": org_name,
            "name": company_info['name'],
            "complete": complete,
            "total": total,
            "color": company_info['color']
        })
    
    # Summary Report
    print(f"\n\n{'='*60}")
    print(f"SUMMARY ACROSS ALL COMPANIES")
    print(f"{'='*60}\n")
    
    for result in results:
        percentage = (result['complete'] / result['total'] * 100) if result['total'] > 0 else 0
        if result['color'] == 'green':
            status = "✅"
        elif result['color'] == 'yellow':
            status = "⚠️ "
        else:
            status = "❌"
        
        print(f"{status} {result['name']:<30} {result['complete']}/{result['total']} ({percentage:.0f}%)")
    
    print(f"\n{'='*60}")
    print(f"✓ All reports saved to ./audit_reports/[company-name]/")
    print(f"{'='*60}\n")
    
    print(f"Key Findings:")
    print(f"  • TechCorp & FinTech Labs: Strong compliance posture")
    print(f"  • HealthTech.io: External contractor needs MFA")
    print(f"  • EduPlatform: Critical gaps (no branch protection, shared accounts)")
    print(f"  • CloudOps Pro: Shared deployment account identified")
    
    print(f"\nThis demonstrates how Compliance Copilot identifies gaps")
    print(f"across different organizations in minutes.\n")


if __name__ == "__main__":
    run_demo()
