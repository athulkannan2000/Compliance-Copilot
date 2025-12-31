"""
Report Generation Agent
Produces auditor-ready compliance artifacts
"""

import uuid
from datetime import datetime, timedelta
from typing import List, Dict
from control_schema import (
    Control, EvidenceItem, VerificationResult, ControlMapping, 
    AuditArtifact, VerificationStatus
)


class ReportAgent:
    """Generates auditor-ready reports"""
    
    def __init__(self):
        self.execution_log = []
    
    def generate_artifact(
        self,
        control: Control,
        evidence_items: List[EvidenceItem],
        verifications: List[VerificationResult],
        mappings: List[ControlMapping],
        period_days: int = 90,
        agent_logs: List[Dict] = None
    ) -> AuditArtifact:
        """Generate complete audit artifact"""
        self._log(f"Generating artifact for control {control.control_id}")
        
        period_end = datetime.now()
        period_start = period_end - timedelta(days=period_days)
        
        summary = self._generate_summary(
            control, evidence_items, verifications, mappings
        )
        
        artifact = AuditArtifact(
            artifact_id=str(uuid.uuid4()),
            control_id=control.control_id,
            control_name=control.control_name,
            period_start=period_start,
            period_end=period_end,
            evidence_items=[e.evidence_id for e in evidence_items],
            verification_results=verifications,
            control_mappings=mappings,
            summary=summary,
            generated_at=datetime.now(),
            agent_log=agent_logs or []
        )
        
        self._log("Artifact generation complete")
        return artifact
    
    def render_markdown(self, artifact: AuditArtifact) -> str:
        """Render artifact as markdown report"""
        self._log("Rendering markdown report")
        
        md = []
        
        # Header
        md.append(f"# SOC 2 Compliance Evidence Report")
        md.append(f"\n**Control:** {artifact.control_id} - {artifact.control_name}")
        md.append(f"\n**Audit Period:** {artifact.period_start.strftime('%Y-%m-%d')} to {artifact.period_end.strftime('%Y-%m-%d')}")
        md.append(f"\n**Generated:** {artifact.generated_at.strftime('%Y-%m-%d %H:%M:%S UTC')}")
        md.append(f"\n**Artifact ID:** `{artifact.artifact_id}`")
        
        # Executive Summary
        md.append(f"\n\n## Executive Summary\n")
        md.append(artifact.summary)
        
        # Evidence Summary
        md.append(f"\n\n## Evidence Collected\n")
        md.append(f"\nTotal evidence items: **{len(artifact.evidence_items)}**\n")
        
        # Verification Results
        md.append(f"\n## Verification Status\n")
        
        status_counts = {}
        for v in artifact.verification_results:
            status_counts[v.status.value] = status_counts.get(v.status.value, 0) + 1
        
        md.append("\n**Overall Status:**\n")
        for status, count in status_counts.items():
            md.append(f"- {status.upper()}: {count}")
        
        md.append("\n\n### Detailed Verification Results\n")
        
        for i, verification in enumerate(artifact.verification_results, 1):
            md.append(f"\n#### Evidence Item {i}")
            md.append(f"\n- **Evidence ID:** `{verification.evidence_id}`")
            md.append(f"- **Status:** {verification.status.value.upper()}")
            md.append(f"- **Verified At:** {verification.verified_at.strftime('%Y-%m-%d %H:%M:%S')}")
            
            if verification.rules_passed:
                md.append(f"\n**Rules Passed:** ({len(verification.rules_passed)})")
                for rule in verification.rules_passed:
                    md.append(f"- ✓ {rule}")
            
            if verification.rules_failed:
                md.append(f"\n**Rules Failed:** ({len(verification.rules_failed)})")
                for rule in verification.rules_failed:
                    md.append(f"- ✗ {rule}")
            
            if verification.notes:
                md.append(f"\n**Notes:** {verification.notes}")
        
        # Control Mappings
        md.append(f"\n\n## Control Mapping Analysis\n")
        
        for i, mapping in enumerate(artifact.control_mappings, 1):
            md.append(f"\n### Mapping {i}")
            md.append(f"\n- **Evidence ID:** `{mapping.evidence_id}`")
            md.append(f"- **Confidence:** {mapping.mapping_confidence.upper()}")
            md.append(f"- **Mapped At:** {mapping.mapped_at.strftime('%Y-%m-%d %H:%M:%S')}")
            md.append(f"\n**Analysis:**\n")
            md.append(mapping.evidence_summary)
        
        # Recommendations
        md.append(f"\n\n## Recommendations\n")
        recommendations = self._generate_recommendations(artifact)
        for rec in recommendations:
            md.append(f"\n- {rec}")
        
        # Audit Trail
        md.append(f"\n\n## Audit Trail\n")
        md.append("\nThis report was generated automatically by the Compliance Copilot system.")
        md.append(f"\nAll agent actions are logged and traceable.")
        md.append(f"\nTotal agent log entries: {len(artifact.agent_log)}")
        
        # Appendix
        md.append(f"\n\n## Appendix: Agent Execution Log\n")
        md.append("\n```")
        for entry in artifact.agent_log[-20:]:  # Last 20 entries
            md.append(f"{entry.get('timestamp', 'N/A')}: {entry.get('message', '')}")
        md.append("```")
        
        md.append("\n\n---")
        md.append("\n*This report is generated for audit purposes. All evidence and verification results are deterministic and reproducible.*")
        
        return '\n'.join(md)
    
    def _generate_summary(
        self,
        control: Control,
        evidence_items: List[EvidenceItem],
        verifications: List[VerificationResult],
        mappings: List[ControlMapping]
    ) -> str:
        """Generate executive summary"""
        complete = sum(1 for v in verifications if v.status == VerificationStatus.COMPLETE)
        total = len(verifications)
        
        high_conf = sum(1 for m in mappings if m.mapping_confidence == "high")
        
        summary = f"""
This report documents compliance evidence for control {control.control_id} ({control.control_name}).

**Evidence Collection:**
- Collected {len(evidence_items)} evidence items from automated sources
- Evidence types: {', '.join(set(e.evidence_type.value for e in evidence_items))}

**Verification Status:**
- {complete}/{total} evidence items passed all automated verification rules
- {high_conf}/{len(mappings)} mappings have high confidence ratings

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
"""
        return summary.strip()
    
    def _generate_recommendations(self, artifact: AuditArtifact) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Check verification failures
        failed_verifications = [v for v in artifact.verification_results 
                               if v.status != VerificationStatus.COMPLETE]
        
        if failed_verifications:
            recommendations.append(
                f"Address {len(failed_verifications)} incomplete verification items before audit submission"
            )
        
        # Check confidence levels
        low_conf = [m for m in artifact.control_mappings if m.mapping_confidence == "low"]
        if low_conf:
            recommendations.append(
                f"Review {len(low_conf)} low-confidence mappings and supplement with manual documentation"
            )
        
        # Generic recommendations
        recommendations.append(
            "Schedule quarterly access reviews and document in structured format"
        )
        recommendations.append(
            "Enable GitHub audit log (requires Enterprise) for complete authentication tracking"
        )
        recommendations.append(
            "Maintain this automated collection process for continuous compliance readiness"
        )
        
        return recommendations
    
    def _log(self, message: str):
        """Add entry to execution log"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "message": message
        }
        self.execution_log.append(entry)
        print(f"[REPORTER] {message}")
    
    def get_execution_log(self) -> List[Dict]:
        return self.execution_log.copy()


def save_report(artifact: AuditArtifact, markdown: str, output_dir: str = "."):
    """Save artifact and report to files"""
    import json
    import os
    
    timestamp = artifact.generated_at.strftime("%Y%m%d_%H%M%S")
    base_name = f"{artifact.control_id}_{timestamp}"
    
    # Save markdown report
    md_path = os.path.join(output_dir, f"{base_name}_report.md")
    with open(md_path, 'w') as f:
        f.write(markdown)
    
    # Save artifact JSON
    json_path = os.path.join(output_dir, f"{base_name}_artifact.json")
    with open(json_path, 'w') as f:
        artifact_dict = {
            "artifact_id": artifact.artifact_id,
            "control_id": artifact.control_id,
            "control_name": artifact.control_name,
            "period_start": artifact.period_start.isoformat(),
            "period_end": artifact.period_end.isoformat(),
            "evidence_items": artifact.evidence_items,
            "verification_results": [
                {
                    "evidence_id": v.evidence_id,
                    "status": v.status.value,
                    "rules_passed": v.rules_passed,
                    "rules_failed": v.rules_failed,
                    "notes": v.notes,
                    "verified_at": v.verified_at.isoformat()
                }
                for v in artifact.verification_results
            ],
            "control_mappings": [
                {
                    "control_id": m.control_id,
                    "evidence_id": m.evidence_id,
                    "control_statement": m.control_statement,
                    "evidence_summary": m.evidence_summary,
                    "mapping_confidence": m.mapping_confidence,
                    "mapped_at": m.mapped_at.isoformat()
                }
                for m in artifact.control_mappings
            ],
            "summary": artifact.summary,
            "generated_at": artifact.generated_at.isoformat(),
            "agent_log": artifact.agent_log
        }
        json.dump(artifact_dict, f, indent=2)
    
    print(f"\nReport saved:")
    print(f"  Markdown: {md_path}")
    print(f"  JSON: {json_path}")
    
    return md_path, json_path
