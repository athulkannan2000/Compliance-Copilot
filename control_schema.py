"""
SOC 2 Control Decomposition
Focus: CC6.1 - Logical Access Controls
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum
from datetime import datetime


class VerificationStatus(Enum):
    PENDING = "pending"
    COMPLETE = "complete"
    INCOMPLETE = "incomplete"
    FAILED = "failed"


class EvidenceType(Enum):
    ACCESS_LOG = "access_log"
    USER_LIST = "user_list"
    PERMISSION_CONFIG = "permission_config"
    MFA_STATUS = "mfa_status"
    REVIEW_LOG = "review_log"


@dataclass
class EvidenceRequirement:
    """What evidence is needed for a control"""
    evidence_type: EvidenceType
    description: str
    verification_rules: List[str]
    required_fields: List[str]
    min_sample_size: Optional[int] = None


@dataclass
class Control:
    """SOC 2 Control Definition"""
    control_id: str
    control_name: str
    control_description: str
    evidence_requirements: List[EvidenceRequirement]
    
    def get_required_evidence_types(self) -> List[EvidenceType]:
        return [req.evidence_type for req in self.evidence_requirements]


@dataclass
class SourceSystem:
    """External system that provides evidence"""
    system_name: str
    system_type: str
    connection_params: Dict[str, str]
    last_sync: Optional[datetime] = None


@dataclass
class EvidenceItem:
    """Raw evidence collected from a source"""
    evidence_id: str
    evidence_type: EvidenceType
    source_system: str
    collected_at: datetime
    raw_data: Dict
    metadata: Dict = field(default_factory=dict)


@dataclass
class VerificationResult:
    """Result of verifying evidence against rules"""
    evidence_id: str
    status: VerificationStatus
    rules_passed: List[str]
    rules_failed: List[str]
    notes: str
    verified_at: datetime


@dataclass
class ControlMapping:
    """Maps evidence to control language"""
    control_id: str
    evidence_id: str
    control_statement: str  # Original control language
    evidence_summary: str  # LLM-generated summary
    mapping_confidence: str  # high/medium/low
    mapped_at: datetime
    llm_prompt: str  # Full prompt used
    llm_response: str  # Full LLM response
    

@dataclass
class AuditArtifact:
    """Final auditor-ready output"""
    artifact_id: str
    control_id: str
    control_name: str
    period_start: datetime
    period_end: datetime
    evidence_items: List[str]  # List of evidence IDs
    verification_results: List[VerificationResult]
    control_mappings: List[ControlMapping]
    summary: str
    generated_at: datetime
    agent_log: List[Dict]  # Full execution log


# SOC 2 CC6.1 Control Definition
CC6_1_CONTROL = Control(
    control_id="CC6.1",
    control_name="Logical and Physical Access Controls",
    control_description=(
        "The entity implements logical access security software, infrastructure, "
        "and architectures over protected information assets to protect them from "
        "security events to meet the entity's objectives."
    ),
    evidence_requirements=[
        EvidenceRequirement(
            evidence_type=EvidenceType.USER_LIST,
            description="List of all users with system access",
            verification_rules=[
                "All users must have unique identifiers",
                "No shared accounts exist",
                "All users belong to organization domain"
            ],
            required_fields=["user_id", "username", "email", "role", "created_at"],
            min_sample_size=None
        ),
        EvidenceRequirement(
            evidence_type=EvidenceType.PERMISSION_CONFIG,
            description="Repository access permissions and branch protection rules",
            verification_rules=[
                "Default branch has protection enabled",
                "Require pull request reviews before merging",
                "Restrict who can push to matching branches"
            ],
            required_fields=["repository", "branch", "protection_rules"],
            min_sample_size=5
        ),
        EvidenceRequirement(
            evidence_type=EvidenceType.MFA_STATUS,
            description="Multi-factor authentication status for all users",
            verification_rules=[
                "100% of users have MFA enabled",
                "MFA enforcement policy exists"
            ],
            required_fields=["user_id", "mfa_enabled"],
            min_sample_size=None
        ),
        EvidenceRequirement(
            evidence_type=EvidenceType.ACCESS_LOG,
            description="Access logs showing authentication events",
            verification_rules=[
                "Logs exist for audit period",
                "Failed login attempts are logged",
                "Successful logins show MFA verification"
            ],
            required_fields=["timestamp", "user_id", "event_type", "result"],
            min_sample_size=10
        ),
        EvidenceRequirement(
            evidence_type=EvidenceType.REVIEW_LOG,
            description="Quarterly access review documentation",
            verification_rules=[
                "Review completed within last 90 days",
                "All users were reviewed",
                "Sign-off from authorized personnel"
            ],
            required_fields=["review_date", "reviewer", "users_reviewed", "action_items"],
            min_sample_size=1
        )
    ]
)


def get_control_by_id(control_id: str) -> Optional[Control]:
    """Retrieve control definition by ID"""
    if control_id == "CC6.1":
        return CC6_1_CONTROL
    return None
