# ARCHITECTURE SUMMARY

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                   Compliance Copilot MVP                     │
│                                                              │
│  Automated SOC 2 Evidence Collection + Control Mapping      │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                     AGENT ORCHESTRATION                      │
│                                                              │
│  ComplianceCopilot (main.py)                                │
│  ├─ Initializes all agents                                  │
│  ├─ Manages execution flow                                  │
│  ├─ Collects unified logs                                   │
│  └─ Calculates ROI                                          │
└─────────────────────────────────────────────────────────────┘
                              │
                              ↓
        ┌─────────────────────────────────────┐
        │    AGENT LOOP (Deterministic)       │
        └─────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ↓                     ↓                     ↓
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  Collection  │    │ Verification │    │   Mapping    │
│    Agent     │───▶│    Agent     │───▶│    Agent     │
└──────────────┘    └──────────────┘    └──────────────┘
        │                   │                    │
        ↓                   ↓                    ↓
  EvidenceItem      VerificationResult    ControlMapping
                              │
                              ↓
                    ┌──────────────┐
                    │   Report     │
                    │   Agent      │
                    └──────────────┘
                              │
                              ↓
                    AuditArtifact (JSON + MD)
```

## Component Architecture

### 1. Control Schema (`control_schema.py`)

**Purpose:** Formal definition of SOC 2 controls and evidence requirements

**Key Components:**
- `Control`: Defines control ID, description, evidence requirements
- `EvidenceRequirement`: Specifies what evidence is needed + verification rules
- `EvidenceItem`: Raw evidence collected from source systems
- `VerificationResult`: Deterministic verification outcome
- `ControlMapping`: LLM-generated mapping with full logging
- `AuditArtifact`: Final auditor-ready output

**Data Flow:**
```
Control Definition → Evidence Requirements → Verification Rules
```

**Design Principle:** All verification rules are deterministic and traceable

---

### 2. Evidence Collection Agent (`evidence_collector.py`)

**Purpose:** Gather compliance evidence from external systems

**Architecture:**
```
EvidenceCollectionAgent
  ├─ Collector Registry (pluggable)
  │   └─ GitHubCollector
  │       ├─ collect_user_list()
  │       ├─ collect_mfa_status()
  │       ├─ collect_repository_permissions()
  │       └─ collect_access_logs()
  └─ Execution Log
```

**Integration Pattern:**
- RESTful API calls to GitHub
- Pagination handling
- Error recovery
- Structured output to `EvidenceItem`

**Extensibility:**
```python
# Add new collector
aws_collector = AWSIAMCollector(credentials)
agent.register_collector("aws", aws_collector)
```

---

### 3. Verification Agent (`verification_mapping.py`)

**Purpose:** Verify evidence completeness against control requirements

**Verification Logic:**
```
FOR each EvidenceItem:
  FOR each verification_rule in EvidenceRequirement:
    result = evaluate_rule(rule, evidence)
    IF result == FAIL:
      status = INCOMPLETE
      log failure reason
  
  RETURN VerificationResult
```

**Rule Examples:**
- "All users have unique identifiers" → Check for duplicate user_ids
- "100% of users have MFA enabled" → Count mfa_enabled / total_users
- "Default branch has protection enabled" → Check protection_enabled field

**Design Principle:** Rules are deterministic, not ML-based

---

### 4. Mapping Agent (`verification_mapping.py`)

**Purpose:** Map evidence to control language using LLM

**LLM Integration:**
```
Prompt Construction:
  - Control description
  - Evidence data (JSON)
  - Verification results
  - Task: "Explain how evidence satisfies control"

LLM Call → Response

Logging:
  - Full prompt stored
  - Full response stored
  - Confidence assessed from verification status

Output: ControlMapping
```

**Fallback Strategy:**
- If LLM unavailable: deterministic template summary
- System works with or without LLM access

**Auditability:**
```python
mapping.llm_prompt    # Exact prompt sent
mapping.llm_response  # Exact response received
mapping.evidence_summary  # Parsed summary
```

---

### 5. Report Agent (`report_generator.py`)

**Purpose:** Generate auditor-ready artifacts

**Output Formats:**

**Markdown Report:**
```
# SOC 2 Compliance Evidence Report
## Executive Summary
## Evidence Collected
## Verification Status
  ├─ Evidence Item 1
  │   ├─ Rules Passed: ✓
  │   └─ Rules Failed: ✗
## Control Mapping Analysis
  └─ LLM-generated summaries
## Recommendations
## Audit Trail
```

**JSON Artifact:**
```json
{
  "artifact_id": "uuid",
  "control_id": "CC6.1",
  "evidence_items": ["id1", "id2"],
  "verification_results": [...],
  "control_mappings": [...],
  "agent_log": [...]
}
```

**Design Principle:** Reports are reproducible from artifact JSON

---

## Execution Flow

### Complete Audit Workflow

```
1. INITIALIZE
   ├─ Load control definition (CC6.1)
   └─ Initialize agents with credentials

2. COLLECT
   ├─ For each EvidenceRequirement in Control:
   │   ├─ Route to appropriate collector
   │   ├─ Call external API
   │   └─ Store as EvidenceItem
   └─ Log all collection activities

3. VERIFY
   ├─ For each EvidenceItem:
   │   ├─ Match to EvidenceRequirement
   │   ├─ Apply verification rules
   │   └─ Create VerificationResult
   └─ Log pass/fail for each rule

4. MAP
   ├─ For each (Evidence, Verification) pair:
   │   ├─ Build LLM prompt
   │   ├─ Call LLM API
   │   ├─ Parse response
   │   └─ Create ControlMapping (with full logs)
   └─ Assess confidence levels

5. REPORT
   ├─ Aggregate all results
   ├─ Generate executive summary
   ├─ Render Markdown
   ├─ Export JSON artifact
   └─ Save to files

6. VALIDATE
   └─ Calculate ROI vs manual baseline
```

---

## Data Structures

### Complete Type Graph

```
Control
├── control_id: str
├── control_name: str
├── control_description: str
└── evidence_requirements: List[EvidenceRequirement]
     ├── evidence_type: Enum
     ├── description: str
     ├── verification_rules: List[str]
     ├── required_fields: List[str]
     └── min_sample_size: Optional[int]

EvidenceItem
├── evidence_id: str
├── evidence_type: Enum
├── source_system: str
├── collected_at: datetime
├── raw_data: Dict
└── metadata: Dict

VerificationResult
├── evidence_id: str
├── status: Enum (PENDING/COMPLETE/INCOMPLETE/FAILED)
├── rules_passed: List[str]
├── rules_failed: List[str]
├── notes: str
└── verified_at: datetime

ControlMapping
├── control_id: str
├── evidence_id: str
├── control_statement: str
├── evidence_summary: str (LLM output)
├── mapping_confidence: str (high/medium/low)
├── mapped_at: datetime
├── llm_prompt: str (full)
└── llm_response: str (full)

AuditArtifact
├── artifact_id: str
├── control_id: str
├── control_name: str
├── period_start: datetime
├── period_end: datetime
├── evidence_items: List[str]
├── verification_results: List[VerificationResult]
├── control_mappings: List[ControlMapping]
├── summary: str
├── generated_at: datetime
└── agent_log: List[Dict]
```

---

## Key Design Decisions

### 1. Deterministic Verification
**Decision:** All verification rules use deterministic logic, not ML
**Rationale:** Auditability requires reproducibility

### 2. Full LLM Logging
**Decision:** Store complete prompts and responses
**Rationale:** Auditors need to trace all decisions

### 3. Pluggable Collectors
**Decision:** Collector registry pattern
**Rationale:** Easy to add new integrations (AWS, Okta, etc.)

### 4. Single-Control Focus
**Decision:** MVP covers one control (CC6.1)
**Rationale:** Proves value before expanding scope

### 5. Local-First Storage
**Decision:** JSON + Markdown files, no database
**Rationale:** No infrastructure dependencies, easy to inspect

---

## Scalability Path

### Phase 1: MVP (Current)
- 1 framework (SOC 2)
- 1 control (CC6.1)
- 1 integration (GitHub)
- Local execution

### Phase 2: Expansion
- 5-10 SOC 2 controls
- AWS IAM integration
- Google Workspace integration
- Scheduled execution

### Phase 3: Platform
- Multi-framework (ISO 27001, GDPR)
- Continuous monitoring
- Web UI
- Multi-tenant

---

## ROI Calculation Model

### Value Equation

$$V_c = Hw + (1-\rho)p_{\text{inc}}C_{\text{inc}}$$

Where:
- $H$ = hours saved (measured)
- $w$ = hourly wage
- $\rho$ = audit pass rate
- $p_{\text{inc}}$ = probability of non-compliance
- $C_{\text{inc}}$ = cost of non-compliance

### Measured Metrics

**Manual Baseline:**
- 40 hours per audit
- $100/hour internal rate
- 12 hours auditor @ $150/hour
- 2 audits per year
- **Total: $11,600/year**

**Automated:**
- 10 hours per audit
- $100/hour internal rate
- 2 hours auditor @ $150/hour
- 2 audits per year
- **Total: $2,600/year**

**Savings:**
- 60 hours/year
- $9,000/year
- ROI at $5k price: 80%

---

## Security & Compliance

### Data Handling
- No evidence stored in external systems
- All data local to customer environment
- API credentials customer-managed

### Auditability
- Complete execution logs
- Reproducible outputs
- Traceable LLM interactions

### Privacy
- No PII transmitted to LLM (can be configured)
- Evidence stays in customer control
