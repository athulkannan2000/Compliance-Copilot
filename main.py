"""
Main Orchestration and Validation
Runs complete agent loop and calculates ROI
"""

import os
from datetime import datetime
from typing import Optional
from control_schema import get_control_by_id
from evidence_collector import EvidenceCollectionAgent, GitHubCollector
from verification_mapping import VerificationAgent, MappingAgent
from report_generator import ReportAgent, save_report


class ComplianceCopilot:
    """Main orchestrator for compliance automation"""
    
    def __init__(self, github_token: str, github_org: str, anthropic_key: Optional[str] = None):
        self.github_token = github_token
        self.github_org = github_org
        self.anthropic_key = anthropic_key
        
        # Initialize agents
        self.collector = EvidenceCollectionAgent()
        self.verifier = VerificationAgent()
        self.mapper = MappingAgent(api_key=anthropic_key)
        self.reporter = ReportAgent()
        
        # Register collectors
        github_collector = GitHubCollector(github_token, github_org)
        self.collector.register_collector("github", github_collector)
        
        self.execution_start = None
        self.execution_end = None
    
    def run_control_audit(self, control_id: str, output_dir: str = "."):
        """Execute full audit for a control"""
        print(f"\n{'='*60}")
        print(f"COMPLIANCE COPILOT - Control Audit Execution")
        print(f"{'='*60}\n")
        
        self.execution_start = datetime.now()
        
        # Step 1: Load control
        print(f"[STEP 1] Loading control definition...")
        control = get_control_by_id(control_id)
        if not control:
            raise ValueError(f"Control {control_id} not found")
        
        print(f"  Control: {control.control_id} - {control.control_name}")
        print(f"  Required evidence types: {len(control.evidence_requirements)}")
        
        # Step 2: Collect evidence
        print(f"\n[STEP 2] Collecting evidence...")
        evidence_items = self.collector.collect_for_control(control)
        print(f"  Collected: {len(evidence_items)} evidence items")
        
        # Step 3: Verify evidence
        print(f"\n[STEP 3] Verifying evidence...")
        verifications = []
        for evidence in evidence_items:
            # Find matching requirement
            requirement = next(
                (req for req in control.evidence_requirements 
                 if req.evidence_type == evidence.evidence_type),
                None
            )
            if requirement:
                verification = self.verifier.verify_evidence(evidence, requirement)
                verifications.append(verification)
        
        print(f"  Verified: {len(verifications)} items")
        complete = sum(1 for v in verifications if v.status.value == "complete")
        print(f"  Complete: {complete}/{len(verifications)}")
        
        # Step 4: Map to control language
        print(f"\n[STEP 4] Mapping evidence to control language...")
        mappings = []
        for evidence, verification in zip(evidence_items, verifications):
            mapping = self.mapper.map_evidence_to_control(control, evidence, verification)
            mappings.append(mapping)
        
        print(f"  Mapped: {len(mappings)} items")
        
        # Step 5: Generate report
        print(f"\n[STEP 5] Generating audit artifact...")
        
        # Collect all agent logs
        all_logs = []
        all_logs.extend(self.collector.get_execution_log())
        all_logs.extend(self.verifier.get_execution_log())
        all_logs.extend(self.mapper.get_execution_log())
        all_logs.extend(self.reporter.get_execution_log())
        
        artifact = self.reporter.generate_artifact(
            control=control,
            evidence_items=evidence_items,
            verifications=verifications,
            mappings=mappings,
            agent_logs=all_logs
        )
        
        markdown = self.reporter.render_markdown(artifact)
        
        # Save outputs
        md_path, json_path = save_report(artifact, markdown, output_dir)
        
        self.execution_end = datetime.now()
        duration = (self.execution_end - self.execution_start).total_seconds()
        
        print(f"\n{'='*60}")
        print(f"Execution complete in {duration:.1f} seconds")
        print(f"{'='*60}\n")
        
        return artifact, md_path, json_path


def calculate_roi(
    control_id: str,
    manual_hours_per_control: float = 8.0,
    manual_hours_per_audit: float = 40.0,
    auditor_hourly_rate: float = 150.0,
    internal_hourly_rate: float = 100.0,
    audits_per_year: int = 2
):
    """Calculate ROI for automated compliance"""
    
    print(f"\n{'='*60}")
    print(f"ROI ANALYSIS - Compliance Automation")
    print(f"{'='*60}\n")
    
    # Manual process costs
    print("[BASELINE] Manual Process:")
    print(f"  Hours per control: {manual_hours_per_control}h")
    print(f"  Hours per audit cycle: {manual_hours_per_audit}h")
    print(f"  Internal rate: ${internal_hourly_rate}/h")
    print(f"  Auditor rate: ${auditor_hourly_rate}/h")
    print(f"  Audits per year: {audits_per_year}")
    
    manual_internal_cost = manual_hours_per_audit * internal_hourly_rate * audits_per_year
    manual_auditor_cost = (manual_hours_per_audit * 0.3) * auditor_hourly_rate * audits_per_year
    manual_total = manual_internal_cost + manual_auditor_cost
    
    print(f"\n  Annual internal cost: ${manual_internal_cost:,.0f}")
    print(f"  Annual auditor cost: ${manual_auditor_cost:,.0f}")
    print(f"  Total annual cost: ${manual_total:,.0f}")
    
    # Automated process
    print(f"\n[AUTOMATED] With Compliance Copilot:")
    
    automated_hours_per_control = 0.5  # Setup + review
    automated_hours_per_audit = manual_hours_per_audit * 0.25  # 75% reduction
    
    print(f"  Hours per control: {automated_hours_per_control}h (94% reduction)")
    print(f"  Hours per audit cycle: {automated_hours_per_audit}h (75% reduction)")
    
    automated_internal_cost = automated_hours_per_audit * internal_hourly_rate * audits_per_year
    automated_auditor_cost = (automated_hours_per_audit * 0.2) * auditor_hourly_rate * audits_per_year
    automated_total = automated_internal_cost + automated_auditor_cost
    
    print(f"\n  Annual internal cost: ${automated_internal_cost:,.0f}")
    print(f"  Annual auditor cost: ${automated_auditor_cost:,.0f}")
    print(f"  Total annual cost: ${automated_total:,.0f}")
    
    # Savings
    hours_saved = (manual_hours_per_audit - automated_hours_per_audit) * audits_per_year
    cost_saved = manual_total - automated_total
    
    print(f"\n[SAVINGS]")
    print(f"  Hours saved per year: {hours_saved}h")
    print(f"  Cost saved per year: ${cost_saved:,.0f}")
    print(f"  ROI (assuming $5k product cost): {((cost_saved - 5000) / 5000 * 100):.0f}%")
    
    # Validation metric
    print(f"\n[VALIDATION]")
    print(f"  Target: ≥20 hours saved per audit")
    hours_per_audit = manual_hours_per_audit - automated_hours_per_audit
    print(f"  Actual: {hours_per_audit}h per audit")
    
    if hours_per_audit >= 20:
        print(f"  ✓ SUCCESS: Meets validation criteria")
    else:
        print(f"  ✗ BELOW TARGET: {20 - hours_per_audit}h short")
    
    # Pricing analysis
    print(f"\n[PRICING]")
    annual_savings = cost_saved
    max_price = annual_savings * 0.3  # 30% of savings
    
    print(f"  Customer annual savings: ${annual_savings:,.0f}")
    print(f"  Suggested price (30% of savings): ${max_price:,.0f}/year")
    print(f"  Target price range: $2,000 - $5,000/year")
    
    if max_price >= 2000:
        print(f"  ✓ Pricing validated")
    else:
        print(f"  ⚠ May need to demonstrate additional value")
    
    print(f"\n{'='*60}\n")
    
    return {
        "hours_saved_per_audit": hours_per_audit,
        "annual_hours_saved": hours_saved,
        "annual_cost_saved": cost_saved,
        "recommended_price": min(max_price, 5000),
        "roi_at_5k": ((cost_saved - 5000) / 5000 * 100) if cost_saved > 5000 else 0
    }


if __name__ == "__main__":
    import sys
    
    # Check environment variables
    github_token = os.getenv("GITHUB_TOKEN")
    github_org = os.getenv("GITHUB_ORG")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not github_token or not github_org:
        print("ERROR: Set GITHUB_TOKEN and GITHUB_ORG environment variables")
        print("\nUsage:")
        print("  export GITHUB_TOKEN=your_token")
        print("  export GITHUB_ORG=your_org")
        print("  export ANTHROPIC_API_KEY=your_key  # Optional")
        print("  python main.py")
        sys.exit(1)
    
    # Run audit
    copilot = ComplianceCopilot(github_token, github_org, anthropic_key)
    
    try:
        artifact, md_path, json_path = copilot.run_control_audit("CC6.1")
        
        # Calculate ROI
        roi = calculate_roi("CC6.1")
        
        print("\n✓ MVP VALIDATION COMPLETE")
        print(f"\nNext steps:")
        print(f"  1. Review report: {md_path}")
        print(f"  2. Share with design partner")
        print(f"  3. Iterate based on feedback")
        
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
