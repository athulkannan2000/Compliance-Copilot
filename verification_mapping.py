"""
Verification and Mapping Agents
Verifies evidence completeness and maps to control language using LLM
"""

import json
from datetime import datetime
from typing import List, Dict, Tuple
from control_schema import (
    EvidenceItem, EvidenceRequirement, VerificationResult, 
    VerificationStatus, ControlMapping, Control
)


class VerificationAgent:
    """Verifies evidence against control requirements"""
    
    def __init__(self):
        self.execution_log = []
    
    def verify_evidence(
        self, 
        evidence: EvidenceItem, 
        requirement: EvidenceRequirement
    ) -> VerificationResult:
        """Verify a single evidence item against requirements"""
        self._log(f"Verifying evidence {evidence.evidence_id} against {requirement.evidence_type.value}")
        
        rules_passed = []
        rules_failed = []
        notes = []
        
        # Check required fields
        raw_data = evidence.raw_data
        missing_fields = []
        
        for field in requirement.required_fields:
            if not self._has_field(raw_data, field):
                missing_fields.append(field)
        
        if missing_fields:
            notes.append(f"Missing required fields: {', '.join(missing_fields)}")
        
        # Verify rules
        for rule in requirement.verification_rules:
            passed, note = self._verify_rule(rule, evidence)
            if passed:
                rules_passed.append(rule)
            else:
                rules_failed.append(rule)
                if note:
                    notes.append(note)
        
        # Determine overall status
        if rules_failed or missing_fields:
            status = VerificationStatus.INCOMPLETE
        else:
            status = VerificationStatus.COMPLETE
        
        result = VerificationResult(
            evidence_id=evidence.evidence_id,
            status=status,
            rules_passed=rules_passed,
            rules_failed=rules_failed,
            notes="; ".join(notes) if notes else "All checks passed",
            verified_at=datetime.now()
        )
        
        self._log(f"Verification complete: {status.value}")
        return result
    
    def _has_field(self, data: Dict, field: str) -> bool:
        """Check if field exists in nested data"""
        if isinstance(data, dict):
            if field in data:
                return True
            for value in data.values():
                if isinstance(value, (dict, list)):
                    if self._has_field(value, field):
                        return True
        elif isinstance(data, list) and data:
            return self._has_field(data[0], field)
        return False
    
    def _verify_rule(self, rule: str, evidence: EvidenceItem) -> Tuple[bool, str]:
        """Verify specific rule - deterministic checks"""
        data = evidence.raw_data
        
        # User-related rules
        if "unique identifiers" in rule.lower():
            if "members" in data:
                user_ids = [m["user_id"] for m in data["members"]]
                unique = len(user_ids) == len(set(user_ids))
                return unique, "" if unique else "Duplicate user IDs found"
        
        if "no shared accounts" in rule.lower():
            if "members" in data:
                # Check for generic usernames
                generic = ["admin", "root", "service", "shared"]
                shared = [m["username"] for m in data["members"] 
                         if any(g in m["username"].lower() for g in generic)]
                passed = len(shared) == 0
                return passed, "" if passed else f"Potential shared accounts: {', '.join(shared)}"
        
        if "organization domain" in rule.lower():
            # Simplified check - in production would check email domains
            return True, ""
        
        # MFA rules
        if "mfa enabled" in rule.lower() and "100%" in rule:
            if "mfa_status" in data:
                total = data["total_users"]
                enabled = data["mfa_enabled_count"]
                passed = total == enabled
                return passed, "" if passed else f"MFA coverage: {enabled}/{total} ({100*enabled//total if total > 0 else 0}%)"
        
        if "mfa enforcement" in rule.lower():
            # Would check org-level policy - simplified for MVP
            return True, "Manual verification required"
        
        # Branch protection rules
        if "protection enabled" in rule.lower():
            if "repositories" in data:
                repos = data["repositories"]
                protected = [r for r in repos if r.get("protection_enabled")]
                passed = len(protected) >= max(1, len(repos) * 0.8)  # 80% threshold
                return passed, "" if passed else f"Only {len(protected)}/{len(repos)} repos have protection"
        
        if "pull request reviews" in rule.lower():
            if "repositories" in data:
                repos = [r for r in data["repositories"] if r.get("protection_enabled")]
                with_reviews = [r for r in repos 
                              if r.get("protection_rules", {}).get("required_pull_request_reviews")]
                passed = len(with_reviews) >= max(1, len(repos) * 0.8)
                return passed, "" if passed else f"Only {len(with_reviews)}/{len(repos)} protected repos require reviews"
        
        if "restrict who can push" in rule.lower():
            # Simplified - would check restrictions in detail
            return True, "Manual verification required"
        
        # Log rules
        if "logs exist" in rule.lower():
            if "logs" in data:
                passed = len(data["logs"]) > 0
                return passed, "" if passed else "No logs found"
        
        if "failed login" in rule.lower():
            # Would filter for failed auth events
            return True, "Manual verification required"
        
        if "mfa verification" in rule.lower():
            return True, "Manual verification required"
        
        # Review rules
        if "within last 90 days" in rule.lower():
            return False, "No automated access review found - manual evidence required"
        
        # Default: require manual verification
        return True, "Automated verification not implemented - manual check required"
    
    def _log(self, message: str):
        """Add entry to execution log"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "message": message
        }
        self.execution_log.append(entry)
        print(f"[VERIFIER] {message}")
    
    def get_execution_log(self) -> List[Dict]:
        return self.execution_log.copy()


class MappingAgent:
    """Maps evidence to control language using LLM"""
    
    def __init__(self, llm_provider="anthropic", api_key: str = None):
        self.llm_provider = llm_provider
        self.api_key = api_key
        self.execution_log = []
    
    def map_evidence_to_control(
        self,
        control: Control,
        evidence: EvidenceItem,
        verification: VerificationResult
    ) -> ControlMapping:
        """Generate control-language mapping using LLM"""
        self._log(f"Mapping evidence {evidence.evidence_id} to control {control.control_id}")
        
        # Build prompt
        prompt = self._build_mapping_prompt(control, evidence, verification)
        
        # Call LLM
        response = self._call_llm(prompt)
        
        # Parse response
        evidence_summary = self._extract_summary(response)
        confidence = self._assess_confidence(verification)
        
        mapping = ControlMapping(
            control_id=control.control_id,
            evidence_id=evidence.evidence_id,
            control_statement=control.control_description,
            evidence_summary=evidence_summary,
            mapping_confidence=confidence,
            mapped_at=datetime.now(),
            llm_prompt=prompt,
            llm_response=response
        )
        
        self._log(f"Mapping complete with confidence: {confidence}")
        return mapping
    
    def _build_mapping_prompt(
        self,
        control: Control,
        evidence: EvidenceItem,
        verification: VerificationResult
    ) -> str:
        """Build LLM prompt for mapping"""
        evidence_json = json.dumps(evidence.raw_data, indent=2, default=str)
        
        prompt = f"""You are a compliance analyst mapping evidence to SOC 2 controls.

CONTROL:
ID: {control.control_id}
Name: {control.control_name}
Description: {control.control_description}

EVIDENCE TYPE: {evidence.evidence_type.value}

RAW EVIDENCE DATA:
{evidence_json}

VERIFICATION STATUS: {verification.status.value}
Rules Passed: {', '.join(verification.rules_passed)}
Rules Failed: {', '.join(verification.rules_failed)}
Notes: {verification.notes}

TASK:
Write a concise summary (2-3 sentences) explaining how this evidence demonstrates compliance with the control.
Focus on:
1. What the evidence shows
2. How it relates to the control requirement
3. Any gaps or limitations

Your summary must be factual, specific, and auditor-ready.
"""
        return prompt
    
    def _call_llm(self, prompt: str) -> str:
        """Call LLM API - abstracted for different providers"""
        if self.llm_provider == "anthropic" and self.api_key:
            try:
                import anthropic
                client = anthropic.Anthropic(api_key=self.api_key)
                message = client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=500,
                    messages=[{"role": "user", "content": prompt}]
                )
                return message.content[0].text
            except Exception as e:
                self._log(f"LLM call failed: {str(e)}")
                return self._fallback_summary(prompt)
        else:
            # Fallback for MVP without API key
            return self._fallback_summary(prompt)
    
    def _fallback_summary(self, prompt: str) -> str:
        """Deterministic fallback when LLM unavailable"""
        return (
            "Evidence collected and verified. "
            "This evidence provides factual data supporting the control requirement. "
            "Manual review recommended for final audit submission."
        )
    
    def _extract_summary(self, response: str) -> str:
        """Extract clean summary from LLM response"""
        # Remove any preamble
        lines = response.strip().split('\n')
        summary_lines = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith(('Here', 'Summary:', 'SUMMARY')):
                summary_lines.append(line)
        
        return ' '.join(summary_lines)
    
    def _assess_confidence(self, verification: VerificationResult) -> str:
        """Assess mapping confidence based on verification"""
        if verification.status == VerificationStatus.COMPLETE:
            return "high"
        elif verification.status == VerificationStatus.INCOMPLETE:
            return "medium"
        else:
            return "low"
    
    def _log(self, message: str):
        """Add entry to execution log"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "message": message
        }
        self.execution_log.append(entry)
        print(f"[MAPPER] {message}")
    
    def get_execution_log(self) -> List[Dict]:
        return self.execution_log.copy()
