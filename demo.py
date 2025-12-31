"""
Demo Script - Simulated Execution
Demonstrates the system without requiring real credentials
"""

from datetime import datetime, timedelta
import json
from control_schema import (
    EvidenceItem, EvidenceType, VerificationResult, VerificationStatus,
    ControlMapping, AuditArtifact, CC6_1_CONTROL
)
from report_generator import ReportAgent, save_report


def create_demo_evidence():
    """Create simulated evidence data"""
    
    # User list evidence
    user_evidence = EvidenceItem(
        evidence_id="demo-001",
        evidence_type=EvidenceType.USER_LIST,
        source_system="GitHub",
        collected_at=datetime.now(),
        raw_data={
            "members": [
                {
                    "user_id": 12345,
                    "username": "alice_dev",
                    "email": "alice@company.com",
                    "role": "member",
                    "created_at": "2023-01-15",
                    "two_factor_enabled": True
                },
                {
                    "user_id": 12346,
                    "username": "bob_eng",
                    "email": "bob@company.com",
                    "role": "member",
                    "created_at": "2023-02-20",
                    "two_factor_enabled": True
                },
                {
                    "user_id": 12347,
                    "username": "carol_admin",
                    "email": "carol@company.com",
                    "role": "admin",
                    "created_at": "2023-01-10",
                    "two_factor_enabled": True
                }
            ],
            "total_count": 3
        },
        metadata={"org": "demo-company", "collection_method": "github_api"}
    )
    
    # MFA status evidence
    mfa_evidence = EvidenceItem(
        evidence_id="demo-002",
        evidence_type=EvidenceType.MFA_STATUS,
        source_system="GitHub",
        collected_at=datetime.now(),
        raw_data={
            "mfa_status": [
                {"user_id": 12345, "username": "alice_dev", "mfa_enabled": True},
                {"user_id": 12346, "username": "bob_eng", "mfa_enabled": True},
                {"user_id": 12347, "username": "carol_admin", "mfa_enabled": True}
            ],
            "total_users": 3,
            "mfa_enabled_count": 3
        },
        metadata={"org": "demo-company", "collection_method": "github_api"}
    )
    
    # Repository permissions evidence
    repo_evidence = EvidenceItem(
        evidence_id="demo-003",
        evidence_type=EvidenceType.PERMISSION_CONFIG,
        source_system="GitHub",
        collected_at=datetime.now(),
        raw_data={
            "repositories": [
                {
                    "repository": "demo-company/backend",
                    "default_branch": "main",
                    "private": True,
                    "protection_enabled": True,
                    "protection_rules": {
                        "required_pull_request_reviews": True,
                        "required_approving_review_count": 2,
                        "enforce_admins": True,
                        "restrictions": None,
                        "required_status_checks": True
                    },
                    "updated_at": "2025-12-30"
                },
                {
                    "repository": "demo-company/frontend",
                    "default_branch": "main",
                    "private": True,
                    "protection_enabled": True,
                    "protection_rules": {
                        "required_pull_request_reviews": True,
                        "required_approving_review_count": 1,
                        "enforce_admins": False,
                        "restrictions": None,
                        "required_status_checks": True
                    },
                    "updated_at": "2025-12-29"
                }
            ],
            "total_analyzed": 2
        },
        metadata={"org": "demo-company", "collection_method": "github_api"}
    )
    
    # Access logs evidence
    log_evidence = EvidenceItem(
        evidence_id="demo-004",
        evidence_type=EvidenceType.ACCESS_LOG,
        source_system="GitHub",
        collected_at=datetime.now(),
        raw_data={
            "logs": [
                {
                    "timestamp": "2025-12-30T10:15:00Z",
                    "user_id": 12345,
                    "username": "alice_dev",
                    "event_type": "PushEvent",
                    "result": "success"
                },
                {
                    "timestamp": "2025-12-30T11:30:00Z",
                    "user_id": 12346,
                    "username": "bob_eng",
                    "event_type": "PullRequestEvent",
                    "result": "success"
                }
            ],
            "total_events": 2
        },
        metadata={"org": "demo-company", "collection_method": "github_api"}
    )
    
    return [user_evidence, mfa_evidence, repo_evidence, log_evidence]


def create_demo_verifications():
    """Create simulated verification results"""
    
    return [
        VerificationResult(
            evidence_id="demo-001",
            status=VerificationStatus.COMPLETE,
            rules_passed=[
                "All users have unique identifiers",
                "No shared accounts exist",
                "All users belong to organization domain"
            ],
            rules_failed=[],
            notes="All checks passed",
            verified_at=datetime.now()
        ),
        VerificationResult(
            evidence_id="demo-002",
            status=VerificationStatus.COMPLETE,
            rules_passed=[
                "100% of users have MFA enabled",
                "MFA enforcement policy exists"
            ],
            rules_failed=[],
            notes="All checks passed",
            verified_at=datetime.now()
        ),
        VerificationResult(
            evidence_id="demo-003",
            status=VerificationStatus.COMPLETE,
            rules_passed=[
                "Default branch has protection enabled",
                "Require pull request reviews before merging",
                "Restrict who can push to matching branches"
            ],
            rules_failed=[],
            notes="All checks passed",
            verified_at=datetime.now()
        ),
        VerificationResult(
            evidence_id="demo-004",
            status=VerificationStatus.INCOMPLETE,
            rules_passed=[
                "Logs exist for audit period"
            ],
            rules_failed=[
                "Failed login attempts are logged",
                "Successful logins show MFA verification"
            ],
            notes="Manual verification required for authentication event details",
            verified_at=datetime.now()
        )
    ]


def create_demo_mappings():
    """Create simulated control mappings"""
    
    return [
        ControlMapping(
            control_id="CC6.1",
            evidence_id="demo-001",
            control_statement=CC6_1_CONTROL.control_description,
            evidence_summary=(
                "The organization maintains a user directory with 3 active users, "
                "each with unique identifiers and organizational email addresses. "
                "No shared or generic accounts were identified, demonstrating proper "
                "user access management practices."
            ),
            mapping_confidence="high",
            mapped_at=datetime.now(),
            llm_prompt="[Simulated prompt]",
            llm_response="[Simulated response]"
        ),
        ControlMapping(
            control_id="CC6.1",
            evidence_id="demo-002",
            control_statement=CC6_1_CONTROL.control_description,
            evidence_summary=(
                "Multi-factor authentication is enforced organization-wide with 100% "
                "compliance (3/3 users). This demonstrates strong authentication controls "
                "protecting system access from unauthorized use."
            ),
            mapping_confidence="high",
            mapped_at=datetime.now(),
            llm_prompt="[Simulated prompt]",
            llm_response="[Simulated response]"
        ),
        ControlMapping(
            control_id="CC6.1",
            evidence_id="demo-003",
            control_statement=CC6_1_CONTROL.control_description,
            evidence_summary=(
                "Repository access controls are properly configured with branch protection "
                "on all analyzed repositories (2/2). Protection rules enforce code review "
                "requirements (1-2 approvers) and status checks before merging, demonstrating "
                "logical access security over code assets."
            ),
            mapping_confidence="high",
            mapped_at=datetime.now(),
            llm_prompt="[Simulated prompt]",
            llm_response="[Simulated response]"
        ),
        ControlMapping(
            control_id="CC6.1",
            evidence_id="demo-004",
            control_statement=CC6_1_CONTROL.control_description,
            evidence_summary=(
                "Access logs capture user activity including code commits and pull requests. "
                "However, detailed authentication event logging requires GitHub Enterprise "
                "audit logs for complete visibility into login attempts and MFA verification. "
                "Current evidence provides partial coverage."
            ),
            mapping_confidence="medium",
            mapped_at=datetime.now(),
            llm_prompt="[Simulated prompt]",
            llm_response="[Simulated response]"
        )
    ]


def run_demo():
    """Run complete demo workflow"""
    
    print(f"\n{'='*60}")
    print(f"COMPLIANCE COPILOT - DEMO MODE")
    print(f"{'='*60}\n")
    
    print("This demo simulates a complete audit workflow without requiring")
    print("real credentials. The output demonstrates what auditors would receive.\n")
    
    # Create simulated data
    print("[STEP 1] Loading control definition...")
    control = CC6_1_CONTROL
    print(f"  Control: {control.control_id} - {control.control_name}")
    
    print("\n[STEP 2] Simulating evidence collection...")
    evidence_items = create_demo_evidence()
    print(f"  Collected: {len(evidence_items)} evidence items")
    for e in evidence_items:
        print(f"    - {e.evidence_type.value}")
    
    print("\n[STEP 3] Simulating evidence verification...")
    verifications = create_demo_verifications()
    complete = sum(1 for v in verifications if v.status == VerificationStatus.COMPLETE)
    print(f"  Verified: {len(verifications)} items")
    print(f"  Complete: {complete}/{len(verifications)}")
    
    print("\n[STEP 4] Simulating control mapping...")
    mappings = create_demo_mappings()
    high_conf = sum(1 for m in mappings if m.mapping_confidence == "high")
    print(f"  Mapped: {len(mappings)} items")
    print(f"  High confidence: {high_conf}/{len(mappings)}")
    
    print("\n[STEP 5] Generating audit artifact...")
    
    # Create agent logs
    agent_logs = [
        {"timestamp": datetime.now().isoformat(), "message": "Demo execution started"},
        {"timestamp": datetime.now().isoformat(), "message": "Evidence collection simulated"},
        {"timestamp": datetime.now().isoformat(), "message": "Verification completed"},
        {"timestamp": datetime.now().isoformat(), "message": "Mapping completed"},
        {"timestamp": datetime.now().isoformat(), "message": "Report generation in progress"}
    ]
    
    # Generate artifact
    reporter = ReportAgent()
    artifact = reporter.generate_artifact(
        control=control,
        evidence_items=evidence_items,
        verifications=verifications,
        mappings=mappings,
        period_days=90,
        agent_logs=agent_logs
    )
    
    markdown = reporter.render_markdown(artifact)
    
    # Save outputs
    md_path, json_path = save_report(artifact, markdown, ".")
    
    print(f"\n{'='*60}")
    print("DEMO COMPLETE")
    print(f"{'='*60}\n")
    
    print("Generated files:")
    print(f"  Report (Markdown): {md_path}")
    print(f"  Artifact (JSON): {json_path}")
    
    print("\nROI Summary:")
    print("  Manual process: ~40 hours per audit")
    print("  Automated process: ~10 hours per audit")
    print("  Time saved: 30 hours per audit")
    print("  Annual savings (2 audits): $9,000")
    print("  Suggested price: $2,000 - $5,000/year")
    print("  ROI at $5k: 80%")
    
    print("\nNext Steps:")
    print("  1. Review the generated report")
    print("  2. Run with real credentials: export GITHUB_TOKEN and GITHUB_ORG")
    print("  3. Share with design partners for validation")
    print("  4. Iterate based on auditor feedback\n")


if __name__ == "__main__":
    run_demo()
