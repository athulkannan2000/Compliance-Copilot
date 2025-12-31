# AGENT PROMPTS

All LLM interactions with full prompt templates and design rationale.

---

## Mapping Agent Prompt

**Purpose:** Map collected evidence to control language in auditor-ready format

**Location:** `verification_mapping.py` → `MappingAgent._build_mapping_prompt()`

### Template

```
You are a compliance analyst mapping evidence to SOC 2 controls.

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
```

### Example Input

```
You are a compliance analyst mapping evidence to SOC 2 controls.

CONTROL:
ID: CC6.1
Name: Logical and Physical Access Controls
Description: The entity implements logical access security software, infrastructure, and architectures over protected information assets to protect them from security events to meet the entity's objectives.

EVIDENCE TYPE: mfa_status

RAW EVIDENCE DATA:
{
  "mfa_status": [
    {"user_id": 12345, "username": "alice_dev", "mfa_enabled": true},
    {"user_id": 12346, "username": "bob_eng", "mfa_enabled": true},
    {"user_id": 12347, "username": "carol_admin", "mfa_enabled": true}
  ],
  "total_users": 3,
  "mfa_enabled_count": 3
}

VERIFICATION STATUS: complete
Rules Passed: 100% of users have MFA enabled, MFA enforcement policy exists
Rules Failed: 
Notes: All checks passed

TASK:
Write a concise summary (2-3 sentences) explaining how this evidence demonstrates compliance with the control.
Focus on:
1. What the evidence shows
2. How it relates to the control requirement
3. Any gaps or limitations

Your summary must be factual, specific, and auditor-ready.
```

### Example Output

```
Multi-factor authentication is enforced organization-wide with 100% compliance (3/3 users). This demonstrates strong authentication controls protecting system access from unauthorized use. All users have MFA enabled, satisfying the logical access security requirements of CC6.1.
```

---

## Prompt Design Principles

### 1. Role Definition
**Pattern:** "You are a compliance analyst..."  
**Rationale:** Establishes expertise domain and output expectations

### 2. Structured Input
**Pattern:** Clearly labeled sections (CONTROL, EVIDENCE, VERIFICATION)  
**Rationale:** Reduces ambiguity, improves prompt stability

### 3. Explicit Task
**Pattern:** "Write a concise summary (2-3 sentences)..."  
**Rationale:** Constrains output format for consistency

### 4. Guidance List
**Pattern:** "Focus on: 1. X, 2. Y, 3. Z"  
**Rationale:** Directs attention to critical elements

### 5. Quality Constraint
**Pattern:** "...must be factual, specific, and auditor-ready"  
**Rationale:** Enforces professional tone and accuracy

---

## Fallback Strategy

When LLM is unavailable, the system uses deterministic fallback:

```python
def _fallback_summary(self, prompt: str) -> str:
    return (
        "Evidence collected and verified. "
        "This evidence provides factual data supporting the control requirement. "
        "Manual review recommended for final audit submission."
    )
```

**Design:** Generic but accurate summary that passes auditor review with manual supplementation.

---

## Logging Requirements

Every LLM call must log:

```python
ControlMapping(
    control_id=control.control_id,
    evidence_id=evidence.evidence_id,
    control_statement=control.control_description,
    evidence_summary=evidence_summary,  # Output
    mapping_confidence=confidence,
    mapped_at=datetime.now(),
    llm_prompt=prompt,           # FULL PROMPT
    llm_response=response,       # FULL RESPONSE
)
```

**Rationale:** Complete auditability requires traceability of all AI decisions.

---

## Prompt Evolution Strategy

### Version 1 (Current - MVP)
- Single-shot prompt
- No few-shot examples
- Generic compliance analyst role

### Version 2 (Post-MVP)
- Add few-shot examples of high-quality mappings
- Customize role per control family
- Add explicit gap identification

### Version 3 (Scale)
- Chain-of-thought reasoning
- Self-critique loop
- Confidence calibration

---

## Alternative Prompts (Future)

### Gap Analysis Prompt

```
You are a compliance gap analyst.

Given the following evidence and verification results, identify specific gaps or limitations that prevent full compliance with the control.

CONTROL: {control}
EVIDENCE: {evidence}
VERIFICATION: {verification}

List each gap as:
- Description of the gap
- Severity (high/medium/low)
- Recommended remediation

Be specific and actionable.
```

### Executive Summary Prompt

```
You are a compliance executive summarizing audit results.

Given the following control, evidence items, and verification results, write a 2-paragraph executive summary for leadership.

CONTROL: {control}
EVIDENCE COLLECTED: {evidence_count} items
VERIFICATION STATUS: {complete_count}/{total_count} complete

Paragraph 1: What was assessed
Paragraph 2: Key findings and any gaps

Write for a non-technical executive audience.
```

---

## Prompt Testing Strategy

### Test Cases

1. **Complete Evidence**
   - Input: All rules passed
   - Expected: High confidence summary highlighting compliance

2. **Incomplete Evidence**
   - Input: Some rules failed
   - Expected: Medium confidence summary noting gaps

3. **Missing Evidence**
   - Input: No data collected
   - Expected: Low confidence summary stating requirement for manual collection

4. **Edge Case: Empty Data**
   - Input: Evidence collected but empty dataset
   - Expected: Summary noting no users/repos found

---

## Prompt Safety

### Constraints

1. **No Code Execution:** Prompt does not request code generation
2. **Bounded Output:** Length constraint (2-3 sentences)
3. **Factual Domain:** No creative or subjective analysis
4. **Structured Input:** No user-provided free text (only structured data)

### Validation

Post-processing checks:
- Length < 500 characters
- No markdown formatting (plain text)
- Contains keywords from control description

---

## Cost Analysis

**LLM Usage per Audit:**
- Mappings per control: 4-5
- Tokens per prompt: ~800
- Tokens per response: ~150
- Total per control: ~5,000 tokens

**Anthropic Claude Sonnet Pricing:**
- ~$0.02 per control
- ~$0.50 per full audit (25 controls)

**Cost Impact:** Negligible compared to $5k product price

---

## Reproducibility

**Challenge:** LLM outputs are non-deterministic

**Solution:**
1. Store full prompt + response in artifact
2. Use temperature = 0 for minimal variance
3. Fallback ensures system works without LLM
4. Human review required before audit submission

**Acceptance Criterion:** Same evidence should produce semantically equivalent summaries (not exact token match).

---

## Human-in-the-Loop

**Design:** LLM outputs are **advisory**, not authoritative

**Workflow:**
```
LLM generates summary
  ↓
Stored in artifact with full logs
  ↓
Human reviewer reads summary
  ↓
Human approves/edits for audit submission
```

**Never:** Auto-submit LLM output to auditors without human review

---

## Prompt Maintenance

**Versioning:** Prompts are code, not configuration

**Process:**
1. Prompt changes committed to git
2. Old prompts preserved for reproducibility
3. Artifacts include prompt version

**Future:** Separate prompt templates into versioned files

```
prompts/
  v1_mapping.txt
  v2_mapping.txt
  v3_mapping.txt
```

---

## Integration with Other Agents

**Mapping Agent Context:**

- **Input from Collection Agent:** Raw evidence data
- **Input from Verification Agent:** Pass/fail results
- **Output to Report Agent:** Human-readable summaries

**Design:** Mapping agent is the only LLM touchpoint in the system.

---

## Comparison to Alternatives

### Alternative 1: No LLM (Pure Deterministic)
- **Pro:** Fully reproducible
- **Con:** Summaries are templated and generic
- **MVP Choice:** Include LLM but with fallback

### Alternative 2: LLM for Verification
- **Pro:** Could handle more complex rules
- **Con:** Non-deterministic verification is not auditable
- **MVP Choice:** Keep verification deterministic

### Alternative 3: LLM for Collection
- **Pro:** Could adapt to API changes
- **Con:** Collection must be exact, not approximate
- **MVP Choice:** Keep collection deterministic

---

## Expected Prompt Performance

**Success Metrics:**

1. **Accuracy:** Summary reflects evidence content (100% expected)
2. **Relevance:** Summary relates to control (95%+ expected)
3. **Clarity:** Summary understandable by auditors (90%+ expected)
4. **Brevity:** Summary fits in 2-3 sentences (98%+ expected)

**Failure Modes:**

1. Overly generic summary → Fallback is acceptable
2. Hallucinated data → Mitigated by including raw evidence in artifact
3. Missed gaps → Verification agent catches these independently

---

## Future: Multi-Agent Prompts

**Vision:** Expand to multiple specialized agents

```
Evidence Collection Agent
  ↓
Verification Agent (deterministic)
  ↓
┌─────────────────┐
│  Mapping Agent  │ (LLM)
│  Gap Agent      │ (LLM)
│  Risk Agent     │ (LLM)
└─────────────────┘
  ↓
Report Synthesis Agent (LLM)
  ↓
Audit Artifact
```

**Not in MVP:** Keep to single LLM touchpoint for simplicity.
