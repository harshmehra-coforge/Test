# Business Requirements Document

## 1. Document Control

| Field | Value |
|---|---|
| Title | Workers' Compensation Insurance Management Web Application |
| Version | 1.0 |
| Date | 2026-12-17 |
| Author | Business Analyst Agent |
| Status | Draft |
| Document approach | Complexity tier M; 8 business capabilities using capability > feature > requirement decomposition. Selected adaptive modules: Current and Future State (new web application changes manual/fragmented work), Data Requirements and Dictionary (policy, claim, medical, payment, and audit data), Integration and Interfaces (external providers and regulatory/reporting dependencies are domain-relevant but specific interfaces are not supplied), Regulatory and Compliance (workers' compensation and insurance obligations), Security, Roles, and Access (sensitive medical and claim data), Process Flows and State Models (FNOL through settlement), Reporting and Analytics (operational, financial, and compliance reporting), Support, SLA, and Operations (operational ownership and measures are not provided), and Glossary (specialized insurance terms). Localization and Multi-Region is omitted because no jurisdictions or regions were supplied; Data Migration and Cutover is omitted because no legacy source was identified; Transition, Training, Change, and Cost-Benefit are omitted because no source detail was provided. |

## 2. Executive Summary

Workers' compensation insurance operations require coordinated handling of employers, employees, policies, workplace injuries or illnesses, claims, adjusters, medical providers, benefits, payments, documents, and regulatory evidence. The requested web application is intended to provide a controlled business platform across the claim lifecycle, from first notice of loss (FNOL) through investigation, benefit administration, dispute handling, and settlement.

The application is expected to improve visibility, consistency, documentation, and coordination while supporting fair and timely claims handling. Domain sources identify policy administration, claims investigation, reserve management, benefit processing, role-based access, audit trails, record retention, and regulatory reporting as central needs. Jurisdiction-specific statutes, deadlines, forms, benefit formulas, privacy laws, retention periods, and integrations have not been provided and must be confirmed before finalization.

## 3. Business Objectives and KPIs

| ID | Objective | KPI / measure | Baseline | Target | Source |
|---|---|---|---|---|---|
| OBJ-01 | Provide a controlled end-to-end workers' compensation claim lifecycle. | Percentage of claims with recorded lifecycle state from FNOL through closure. | Information not provided | Information not provided | User's message; KB documents [6], [7] |
| OBJ-02 | Improve completeness and timeliness of claim investigation and handling. | Claim-file completeness and handling timeliness against applicable rules. | Information not provided | Information not provided | KB documents [6], [7] |
| OBJ-03 | Maintain accurate policy, coverage, employer, employee, and premium information. | Percentage of active records with required fields and current policy terms. | Information not provided | Information not provided | KB documents [5], [8] |
| OBJ-04 | Protect sensitive medical, personal, policy, and claim information. | Unauthorized-access incidents; audit-log completeness. | Information not provided | Information not provided | KB documents [3], [6], [8] |
| OBJ-05 | Support compliant benefits, reserves, payments, dispute handling, and settlement. | Payments, reserves, and decisions supported by documented authority and evidence. | Information not provided | Information not provided | KB documents [5], [6], [7] |
| OBJ-06 | Enable operational, financial, and regulatory oversight. | Availability and timeliness of claims, loss, reserve, compliance, and audit reports. | Information not provided | Information not provided | KB documents [5], [6], [8] |

## 4. Stakeholders

| Stakeholder / role | Responsibility | Decision or input ownership | Source |
|---|---|---|---|
| Insurer operations leadership | Owns business outcomes, service performance, and operating policy. | Scope, priorities, service measures. | User's message; Information not provided |
| Claims representative / adjuster | Acknowledges, assigns, investigates, evaluates, documents, reserves, negotiates, and closes claims. | Claim handling decisions within authority; claim-file completeness. | KB documents [6], [7] |
| Claims supervisor | Oversees assignment, escalation, authority, quality, and workload. | Assignment rules, approvals, escalations. | KB documents [6], [7] |
| Employer / insured | Maintains employer and payroll information, reports incidents, and participates in claim handling. | Employer data, incident facts, policy obligations. | KB documents [5], [8] |
| Injured employee / claimant | Reports injury or illness and receives claim and benefit information. | Personal, incident, medical, and contact information. | KB documents [5], [7], [8] |
| Medical / rehabilitation provider | Supplies treatment, medical evidence, and rehabilitation information where authorized. | Provider, treatment, authorization, and invoice information. | KB documents [3], [5], [7] |
| Finance / payment operations | Processes reserves, benefits, settlements, and payment reconciliation. | Payment approval and financial records. | KB documents [5], [6] |
| Compliance / legal / internal audit | Reviews claim files, privacy, regulatory adherence, and audit evidence. | Compliance interpretation, audit scope, reporting. | KB documents [6], [8] |
| Regulatory authority | Receives required reports and may inspect claim files and records. | Jurisdictional rules and reporting requirements. | KB documents [6], [8] |
| System administrator / access administrator | Manages users, roles, reference data, and access controls. | User provisioning and role assignment. | KB documents [6], [8] |

## 5. Scope

### 5.1 In Scope

- Employer, employee, provider, adjuster, and other party records.
- Workers' compensation policy, coverage, endorsements, exclusions, declarations, payroll, classification, and premium information.
- FNOL and claim intake for work-related injury or illness.
- Claim assignment, investigation, documentation, evaluation, reserves, benefits, payments, disputes, settlement, and closure.
- Medical and rehabilitation information subject to authorization and access restrictions.
- Documents, communications, diary/activity records, decisions, and audit history.
- Role-based access and segregation of sensitive claim information.
- Operational, financial, claims, compliance, and audit reporting.
- Regulatory and privacy evidence management, with jurisdiction-specific rules configurable after confirmation.
- Business-facing integration requirements for providers, payment services, policy/financial systems, and regulators where applicable.

### 5.2 Out of Scope

- Defining a particular jurisdiction's statutory deadlines, benefit formulas, approved forms, retention periods, or filing schedules.
- Selecting or designing the technical architecture, hosting platform, database, APIs, or implementation code.
- Medical diagnosis, clinical decision-making, or treatment authorization policy beyond recording authorized business decisions.
- Underwriting a new insurance product or replacing actuarial methodology.
- Automated legal advice or final legal interpretation of disputed claims.
- Migration from a named legacy system; no legacy source was supplied.
- Mobile-native applications, call-center tooling, or non-web channels; channel requirements were not supplied.
- User stories, acceptance criteria, backlog items, Jira tickets, or implementation plans.

## 6. Capability Requirements

### 6.1 Party and Employer Management

**Purpose and business value:** Establish authoritative records for employers, employees/claimants, providers, adjusters, TPAs, and other parties so policies and claims can be associated with the correct participants. Supports OBJ-01, OBJ-03, and OBJ-04.

**Actors:** Employer, employee/claimant, provider, adjuster, claims supervisor, system administrator, compliance user.

#### 6.1.1 Party Records

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-1.1.1 | The application shall create, view, update, and deactivate employer, employee/claimant, provider, adjuster, TPA, and other party records, identifying the responsible role or user for each change. | Accurate party data is needed to associate policy, claim, medical, and payment activity. | Must | User's message; KB documents [5], [6], [7] |
| BR-1.1.2 | The application shall associate each claim and policy with the relevant employer, employee/claimant, and participating organizations or representatives. | Correct association supports claim handling, benefits, communication, and reporting. | Must | KB documents [5], [6], [7] |
| BR-1.1.3 | The application shall capture employer obligations, business classification, payroll information, and applicable workforce information when provided by an authorized user. | Employer and payroll information supports coverage and premium administration. | Must | KB documents [5], [8] |
| BR-1.1.4 | The application shall record adjuster licensing or qualification information when required for assignment in the applicable jurisdiction. | Some jurisdictions require claims representatives to hold an adjuster license. | Should | KB documents [6], [7] |

**Business rules:**
- **BU-1.1:** IF a party record is deactivated THEN the application shall preserve its historical associations and audit history and shall prevent new associations unless an authorized user reactivates it. (Source: Information not provided; control requirement derived from the need for complete claim files in KB documents [6], [8].)
- **BU-1.2:** IF a jurisdiction requires an adjuster license for a claim type THEN only an adjuster whose recorded license status satisfies that rule may be assigned. (Source: KB documents [6], [7]; jurisdiction-specific rule is an Open Question.)

**Data:** Party (party_id, type, legal_name, contact_details, status); Employer (employer_id, classifications, payroll_period, obligations); Employee/Claimant (employee_id, employer_id, employment_details, contact_details); Provider (provider_id, credentials, service_details); Adjuster (adjuster_id, license_details, territory, workload).

**Exceptions and edge cases:** Duplicate party; incomplete identity or contact information; inactive employer linked to an open claim; expired or unverified adjuster qualification; party requesting access outside its authorized scope.

**Capability NFRs:** Access and audit controls apply through NFR-SEC-01 and NFR-AUD-01. Required field definitions and data-quality thresholds are Open Questions OQ-01 and OQ-02.

**Dependencies and open points:** Policy Administration (6.2), Claim Intake and Assignment (6.3), Security, Roles, and Access (Section 8); OQ-01, OQ-02, OQ-04.

### 6.2 Policy and Coverage Administration

**Purpose and business value:** Maintain policy terms and coverage evidence used to determine whether a reported injury or illness is associated with an applicable workers' compensation policy. Supports OBJ-03 and OBJ-05.

**Actors:** Underwriting/policy operations, employer, adjuster, finance operations, compliance user.

#### 6.2.1 Policy Lifecycle and Terms

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-2.1.1 | The application shall create and maintain policy records including policy number, insured employer, effective period, jurisdictions, coverage, exclusions, limits, conditions, declarations, endorsements, and statutory terms when applicable. | Claims and premium decisions depend on authoritative policy terms. | Must | KB documents [5], [8] |
| BR-2.1.2 | The application shall preserve each policy version and show which endorsement or later policy term supersedes a conflicting prior term. | Version history supports accurate coverage decisions and audit review. | Must | KB document [8] |
| BR-2.1.3 | The application shall allow authorized users to record payroll, business classification, experience modification, premium discounts, dividend plans, and premium adjustments where applicable. | These factors support premium administration. | Should | KB document [5] |
| BR-2.1.4 | The application shall provide authorized claim users with the policy and coverage information relevant to a claim. | Adjusters need policy evidence to identify coverage and obligations. | Must | KB documents [5], [6], [8] |

**Business rules:**
- **BU-2.1:** IF a claim's incident date falls outside a policy's effective period THEN the application shall flag the coverage association for authorized review and shall not represent the policy as confirmed coverage. (Source: KB documents [5], [8].)
- **BU-2.2:** IF an endorsement applies to a policy period THEN the application shall apply the endorsement's stated precedence over conflicting base-policy terms for authorized review. (Source: KB document [8].)
- **BU-2.3:** IF the applicable jurisdiction requires statutory policy terms or approved forms THEN the application shall retain the applicable reference and approval evidence. (Source: KB documents [5], [8]; jurisdiction and form requirements are Open Question OQ-04.)

**Data:** Policy (policy_id, policy_number, employer_id, status, effective_from, effective_to, jurisdictions); Coverage (coverage_id, policy_id, type, limits, exclusions, conditions); Endorsement (endorsement_id, policy_id, effective_date, terms, precedence); Payroll/Premium record (period, classification, payroll, modifier, adjustment, amount); Policy document (document_id, version, source, effective date).

**Exceptions and edge cases:** Missing policy match; overlapping or conflicting policies; cancelled or expired policy; missing endorsement; policy terms unavailable during FNOL; jurisdiction not configured.

**Capability NFRs:** Policy version history and access logging are required under NFR-AUD-01 and NFR-DATA-01. Coverage determination response measure is an Open Question OQ-05.

**Dependencies and open points:** Party and Employer Management (6.1), Claim Intake (6.3), Regulatory and Compliance (Section 9); OQ-04, OQ-05, OQ-06.

### 6.3 Claim Intake and Assignment

**Purpose and business value:** Capture a complete first notice of loss and route claims to qualified handlers so claim processing begins with traceable facts and ownership. Supports OBJ-01, OBJ-02, and OBJ-05.

**Actors:** Employee/claimant, employer, adjuster, claims supervisor, TPA, provider, intake operator.

#### 6.3.1 First Notice of Loss

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-3.1.1 | The application shall capture an FNOL record for a work-related injury or illness, including claimant, employer, incident date/time/location, description, injury or illness information, witnesses, reporting party, policy reference, and submitted evidence when available. | Complete intake establishes the facts needed to acknowledge, investigate, and evaluate a claim. | Must | KB documents [5], [6], [7] |
| BR-3.1.2 | The application shall generate a unique claim identifier and record the date, time, submitting party, and source of each FNOL submission. | Traceable intake supports timely handling and auditability. | Must | KB documents [6], [7], [8] |
| BR-3.1.3 | The application shall allow an authorized user to link an FNOL to a candidate policy and identify missing or conflicting policy information. | Policy linkage is necessary for coverage review. | Must | KB documents [5], [6] |

#### 6.3.2 Assignment and Acknowledgment

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-3.2.1 | The application shall assign each accepted claim to a claims representative or queue and record assignment time, assignee, assignment reason, and reassignment history. | Clear ownership and workload visibility support timely and accountable handling. | Must | KB documents [6], [7] |
| BR-3.2.2 | The application shall support assignment criteria including territory, claim type, extent of loss, workload, and recorded qualifications when those criteria are configured. | Domain sources identify these factors as relevant to assignment. | Must | KB documents [6], [7] |
| BR-3.2.3 | The application shall record acknowledgment and required contact activity for a claim, including the actor, timestamp, channel, recipient, and outcome. | Documentation of acknowledgment and contact supports fair and timely handling. | Must | KB documents [6], [7] |

**Business rules:**
- **BU-3.1:** IF required FNOL information is missing THEN the application shall identify the missing information and route the record to an intake exception state rather than presenting it as complete. (Source: KB documents [6], [7].)
- **BU-3.2:** IF a claim is assigned THEN the application shall record one accountable assignee or queue and preserve all prior assignments. (Source: KB documents [6], [7].)
- **BU-3.3:** IF a claim requires a licensed adjuster under the applicable jurisdiction THEN the assignment process shall exclude unqualified assignees. (Source: KB documents [6], [7]; jurisdiction-specific condition is OQ-04.)

**Data:** FNOL (fnol_id, claim_id, received_at, reporter, incident facts, injury details, evidence); Claim (claim_id, policy_id, employer_id, claimant_id, jurisdiction, status); Assignment (assignment_id, claim_id, assignee, queue, reason, timestamps); Contact activity (activity_id, actor, channel, outcome).

**Exceptions and edge cases:** Anonymous or third-party report; duplicate FNOL; urgent or catastrophic injury; no policy match; multiple possible policies; unavailable assignment queue; incomplete or contradictory incident facts.

**Capability NFRs:** Submission and assignment timestamps must be retained under NFR-AUD-01; performance and service targets are Open Questions OQ-07 and OQ-08.

**Dependencies and open points:** Policy and Coverage Administration (6.2), Claim Investigation (6.4), Security (Section 8); OQ-04, OQ-07, OQ-08.

### 6.4 Claim Investigation and Evaluation

**Purpose and business value:** Provide a documented, objective process for determining cause, work-relatedness, liability, loss amount, disability classification, and required benefits. Supports OBJ-01, OBJ-02, and OBJ-05.

**Actors:** Adjuster, claims supervisor, employer, claimant, witnesses, medical/rehabilitation provider, legal/compliance reviewer.

#### 6.4.1 Investigation File

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-4.1.1 | The application shall record investigation activities, interviews, evidence requests, evidence received, findings, communications, and decisions against the claim. | A complete claim file supports fair handling, internal review, and regulatory or legal scrutiny. | Must | KB documents [6], [7] |
| BR-4.1.2 | The application shall support claim diary entries, file status notes, preliminary reports, status reports, summarized reports, and requests for assistance or settlement authority. | These records communicate progress, recommendations, and required decisions. | Must | KB documents [6], [7] |
| BR-4.1.3 | The application shall record the investigation conclusion, including cause, work-relatedness/liability assessment, loss amount assessment, disability classification, and supporting evidence where applicable. | Evaluation drives benefit, reserve, payment, and settlement decisions. | Must | KB documents [5], [6], [7] |

#### 6.4.2 Medical and Benefit Evaluation

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-4.2.1 | The application shall record authorized medical, rehabilitation, disability, and treatment information relevant to a claim, including source and authorization status. | Benefits depend on documented injury and treatment evidence while medical data requires controlled handling. | Must | KB documents [3], [5], [7] |
| BR-4.2.2 | The application shall support recording an evaluation outcome of accepted, denied, disputed, or requiring further information, with reason, decision-maker, date, and evidence references. | Explicit outcomes and rationale support transparency and review. | Must | KB documents [6], [7] |

**Business rules:**
- **BU-4.1:** IF medical information is received without the required authorization or legal basis THEN the application shall restrict disclosure and route the record for authorized review. (Source: KB document [3].)
- **BU-4.2:** IF evidence is insufficient to complete evaluation THEN the claim shall remain in a review or information-request state and the missing evidence shall be recorded. (Source: KB documents [6], [7].)
- **BU-4.3:** IF a claim decision is recorded THEN the decision rationale, supporting evidence, decision-maker, and timestamp shall be retained in the claim file. (Source: KB documents [6], [7], [8].)

**Data:** Investigation activity; diary entry; evidence/document; witness; medical record; treatment; authorization; disability classification; evaluation decision; communication.

**Exceptions and edge cases:** Conflicting evidence; claimant disputes evaluation; provider fails to respond; unauthorized medical disclosure; suspected fraud or misrepresentation; catastrophic or complex claim requiring escalation; legal hold.

**Capability NFRs:** Medical and claim records require least-privilege access and immutable change history under NFR-SEC-01 and NFR-AUD-01. Retention period and legal-hold behavior are OQ-09.

**Dependencies and open points:** Party Management (6.1), Policy (6.2), Claim Intake (6.3), Benefits and Settlement (6.5), Regulatory and Compliance (Section 9); OQ-04, OQ-09.

### 6.5 Benefits, Reserves, Payments, Disputes, and Settlement

**Purpose and business value:** Manage financial and benefit obligations from evaluation through closure, with appropriate authority, evidence, and reconciliation. Supports OBJ-02 and OBJ-05.

**Actors:** Adjuster, claims supervisor, finance operations, claimant, employer, provider, legal/compliance reviewer, mediator/arbitrator where applicable.

#### 6.5.1 Benefits and Reserves

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-5.1.1 | The application shall record benefit categories and amounts for medical, rehabilitation, disability income, and other applicable workers' compensation benefits. | Workers' compensation claims may require multiple benefit types. | Must | KB documents [5], [7], [8] |
| BR-5.1.2 | The application shall allow authorized users to establish, revise, approve, and review claim reserves, recording amount, reason, authority, date, and prior values. | Reserves support financial stability and claim oversight. | Must | KB documents [6], [7] |
| BR-5.1.3 | The application shall record payment requests, approvals, disbursements, reversals, and reconciliation status for claim-related benefits and settlements. | Traceable payment records support financial control and claimant service. | Must | KB documents [5], [6] |

#### 6.5.2 Disputes and Closure

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-5.2.1 | The application shall record disputes, mediation, arbitration, settlement offers, settlement authority, agreements, and outcomes when applicable. | Alternative dispute resolution and settlement activity must be visible in the claim file. | Should | KB documents [6], [7] |
| BR-5.2.2 | The application shall support claim closure only when an authorized user records the closure reason, final financial status, outstanding obligations, and required documents. | Controlled closure prevents incomplete or unsupported claim termination. | Must | KB documents [6], [7] |

**Business rules:**
- **BU-5.1:** IF a payment or settlement exceeds the acting user's authority THEN the application shall require approval by an authorized role before recording it as approved. (Source: KB documents [6], [7]; authority thresholds are OQ-10.)
- **BU-5.2:** IF a reserve changes THEN the application shall preserve the prior reserve, new reserve, reason, actor, and timestamp. (Source: KB documents [6], [7].)
- **BU-5.3:** IF outstanding obligations or required documents remain at closure THEN the application shall prevent final closure or route the claim for authorized exception approval. (Source: KB documents [6], [7].)

**Data:** Benefit (benefit_id, category, eligibility basis, amount, period, status); Reserve (reserve_id, amount, reason, authority, history); Payment (payment_id, payee, amount, method, approval, status, reconciliation); Dispute (dispute_id, type, parties, dates, outcome); Settlement (settlement_id, offer, authority, agreement, payment); Closure (reason, date, approver, final status).

**Exceptions and edge cases:** Payment rejection or reversal; duplicate payment; reserve exceeds authority; partial settlement; disputed benefit; unpaid provider invoice; claimant death or change in representation; legal hold prevents closure.

**Capability NFRs:** Financial changes must be traceable under NFR-AUD-01; payment-processing and reconciliation timing are OQ-08 and OQ-10.

**Dependencies and open points:** Claim Evaluation (6.4), Finance integration (Section 7), Security (Section 8), Regulatory (Section 9); OQ-08, OQ-10.

### 6.6 Documents, Communications, and Audit Evidence

**Purpose and business value:** Maintain a complete, retrievable record of decisions, correspondence, evidence, and actions for operational continuity, privacy, legal review, and regulatory audit. Supports OBJ-02, OBJ-04, and OBJ-06.

**Actors:** All authorized operational users, claimant, employer, provider, compliance, legal, auditor.

#### 6.6.1 Records and Communications

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-6.1.1 | The application shall store, classify, version, retrieve, and associate claim, policy, party, medical, payment, and regulatory documents with the applicable record. | Complete records support handling, audit, and continuity. | Must | KB documents [3], [6], [8] |
| BR-6.1.2 | The application shall record inbound and outbound communications, including actor, recipient, channel, timestamp, subject or purpose, and outcome when available. | Communication history demonstrates contact and handling activity. | Must | KB documents [6], [7] |
| BR-6.1.3 | The application shall provide authorized users with an audit history of material creation, access, change, approval, assignment, payment, decision, and closure events. | Audit trails support accountability and compliance. | Must | KB documents [6], [8] |

**Business rules:**
- **BU-6.1:** IF a material claim or policy record changes THEN the application shall retain the prior value, new value, actor, timestamp, and change reason when provided. (Source: KB documents [6], [8].)
- **BU-6.2:** IF a record is subject to legal hold or regulatory preservation THEN deletion or disposition shall be prevented until the hold is released by an authorized role. (Source: KB documents [6], [8]; detailed legal-hold policy is OQ-09.)

**Data:** Document, document version, metadata, communication, audit event, legal hold, retention/disposition record.

**Exceptions and edge cases:** Unsupported or corrupt document; duplicate document; failed upload; restricted document; conflicting versions; requested deletion during legal hold.

**Capability NFRs:** Records must be retrievable by authorized users and protected against unauthorized modification under NFR-SEC-01, NFR-AUD-01, and NFR-DATA-01. Retrieval SLA and retention period are OQ-09 and OQ-11.

**Dependencies and open points:** All capabilities; secure storage and identity services are Information not provided; OQ-09, OQ-11.

### 6.7 Reporting, Compliance, and Oversight

**Purpose and business value:** Provide management, compliance, finance, and regulatory stakeholders with reliable information about claims, losses, reserves, payments, policy activity, performance, and audit posture. Supports OBJ-02, OBJ-05, and OBJ-06.

**Actors:** Operations leadership, claims supervisors, finance, compliance, legal, internal audit, regulators.

#### 6.7.1 Operational and Financial Reporting

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-7.1.1 | The application shall provide authorized users with reports or views of claim counts, lifecycle status, assignment, aging, investigation activity, reserves, benefits, payments, settlements, and closures. | Operational oversight requires visibility across the claim portfolio. | Must | KB documents [6], [7] |
| BR-7.1.2 | The application shall provide reports or views of policy, payroll, premium, coverage, loss, reserve, and payment information at the applicable business aggregation level. | Financial and policy oversight depends on consistent information. | Should | KB documents [5], [8] |
| BR-7.1.3 | The application shall support reporting of performance measures such as loss ratios, claim handling activity, customer satisfaction, and compliance exceptions when source data exists. | Sources identify these measures as useful for claims department oversight. | Should | KB documents [6], [7] |

#### 6.7.2 Compliance and Audit Reporting

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-7.2.1 | The application shall support extraction or presentation of claim files, audit histories, documents, payment records, and policy evidence for authorized internal or regulatory review. | Regulators and auditors may review claim files and records. | Must | KB documents [6], [8] |
| BR-7.2.2 | The application shall support jurisdiction-specific regulatory reports and filing evidence once the applicable jurisdiction, format, frequency, and owner are defined. | Regulatory reporting requirements vary and must be operationalized after jurisdictional decisions. | Must | KB document [8]; jurisdiction details are Information not provided |

**Business rules:**
- **BU-7.1:** IF a report contains medical, personal, or restricted claim information THEN the application shall limit its contents and access to authorized recipients. (Source: KB documents [3], [6], [8].)
- **BU-7.2:** IF a regulatory report is generated or submitted THEN the application shall retain the reporting period, data version, preparer, approver, submission status, and evidence of submission. (Source: KB document [8]; specific filing evidence is OQ-12.)

**Data:** Report definition, filter, metric, report run, claim/policy/financial facts, compliance exception, regulatory filing, approval, submission evidence.

**Exceptions and edge cases:** Incomplete source data; report reconciliation failure; report includes unauthorized data; regulator rejects submission; changed reporting rule; late or corrected filing.

**Capability NFRs:** Reporting access and extracts are subject to NFR-SEC-01 and NFR-DATA-01. Report freshness, calculation precision, and filing deadlines are OQ-06, OQ-08, and OQ-12.

**Dependencies and open points:** All capabilities, policy/financial data, regulatory authorities; OQ-04, OQ-06, OQ-08, OQ-12.

### 6.8 Administration, Workflow, and Service Operations

**Purpose and business value:** Enable authorized administrators to manage users, roles, reference data, workflow configuration, operational exceptions, and service ownership without compromising controlled claim handling. Supports OBJ-01, OBJ-04, and OBJ-06.

**Actors:** System administrator, access administrator, claims supervisor, compliance, operations support.

#### 6.8.1 Configuration and Work Management

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-8.1.1 | The application shall allow authorized administrators to manage users, roles, organizational ownership, and access status and shall record those changes. | Controlled access is required for sensitive claim and medical information. | Must | KB documents [6], [8] |
| BR-8.1.2 | The application shall allow authorized business administrators to maintain configurable reference data used for policy, claim, benefit, document, assignment, and reporting classifications. | Consistent classifications support workflow and reporting. | Should | User's message; Information not provided |
| BR-8.1.3 | The application shall identify failed, blocked, overdue, or unassigned work items and route them to an authorized operational owner. | Exceptions need accountable follow-up to preserve timely handling. | Must | KB documents [6], [7] |
| BR-8.1.4 | The application shall provide operational users with service and processing status information for critical workflows and dependencies. | Operations need visibility into failures that could delay claims or payments. | Should | User's message; Information not provided |

**Business rules:**
- **BU-8.1:** IF a user's access status is suspended or revoked THEN the application shall prevent further access while retaining the user's historical actions. (Source: KB documents [6], [8].)
- **BU-8.2:** IF a workflow item has no owner or exceeds a configured business deadline THEN the application shall flag it for escalation to the configured operational owner. (Source: Information not provided; deadline values are OQ-08.)

**Data:** User, role, organization, permission, reference value, workflow item, exception, escalation, service event, configuration change.

**Exceptions and edge cases:** Conflicting role assignments; administrator unavailable; configuration change affects open claims; workflow dependency unavailable; orphaned work item; revoked user with pending approvals.

**Capability NFRs:** Administrative changes require audit logging under NFR-AUD-01 and least privilege under NFR-SEC-01. Availability, support, and recovery measures are OQ-13.

**Dependencies and open points:** Identity/access service, all workflows, operational support; OQ-08, OQ-13.

## 7. Process Flows and State Models

### 7.1 Claim Lifecycle

| State | Entry condition | Permitted business activity | Exit condition / exception |
|---|---|---|---|
| Reported | FNOL submitted | Validate identity, incident facts, policy candidate, and completeness. | Complete -> Acknowledged; incomplete -> Information Required; duplicate -> Duplicate/Linked. |
| Acknowledged | FNOL accepted | Record acknowledgment, assign queue or handler, initiate contact. | Assigned; assignment failure -> Assignment Exception. |
| Assigned | Accountable handler recorded | Investigate and request evidence. | Investigation Open; unassigned -> Escalation. |
| Investigation Open | Investigation begins | Gather facts, documents, medical evidence, contacts, and policy information. | Evaluation Ready; missing evidence -> Information Required; dispute -> Disputed. |
| Evaluation Ready | Required evidence available | Decide work-relatedness/liability, benefits, and financial treatment. | Accepted, Denied, or Further Review. |
| Accepted | Claim accepted in whole or part | Establish benefits/reserves, authorize services, process payments. | Ongoing Benefits, Settled, or Closed. |
| Denied | Claim denial recorded with rationale | Preserve evidence and support review/dispute. | Disputed, Reopened, or Closed under authorized rule. |
| Disputed | Dispute or ADR recorded | Manage mediation, arbitration, legal review, or negotiation. | Resolved, Settled, or Further Review. |
| Settled | Settlement authorized and recorded | Complete agreement, payments, obligations, and documents. | Closed when closure conditions are satisfied. |
| Closed | Closure approved and final records complete | Retain and report record; prohibit uncontrolled changes. | Reopened only by authorized process; legal hold may prevent disposition. |

**Source:** KB documents [5], [6], [7], [8]. Exact statutory state names and deadlines are OQ-04 and OQ-08.

### 7.2 Policy Lifecycle

Policy records shall support draft/received, active, amended/endorsed, expired/cancelled, and archived states when those states are adopted by policy operations. State definitions and effective-date behavior are Information not provided and must be confirmed under OQ-06.

## 8. Security, Roles, and Access

### 8.1 Role-Permission Matrix

| Role | Party/policy data | Claim and medical data | Financial actions | Reports/audit | Administration |
|---|---|---|---|---|---|
| Employee/claimant | Own record and permitted claim view | Own claim/benefit information only | View permitted payment status | No broad audit access | None |
| Employer/insured | Own organization and associated policy/claim information | Permitted claim information; medical access subject to authorization | View permitted financial status | Organization-scoped reports | None |
| Provider | Own provider record and assigned service data | Authorized treatment/medical submissions | Submit or view permitted invoice/payment status | No broad audit access | None |
| Adjuster/claims representative | Relevant parties and policies | Assigned claims and authorized medical data | Propose or perform actions within authority | Assigned-claim audit/history | None |
| Claims supervisor | Team-scoped records | Team-scoped claims and medical data | Approve actions within authority | Team/portfolio reports and audit | Workflow/assignment configuration as authorized |
| Finance operations | Relevant policy, claim, reserve, and payment data | Minimum necessary claim context | Payment and reconciliation actions | Financial reports and audit | None |
| Compliance/legal/auditor | Authorized cross-portfolio records | Authorized restricted records | Review financial evidence | Compliance and audit evidence | None unless separately authorized |
| System/access administrator | User and configuration data | No routine content access unless separately authorized | No routine payment authority | Access/configuration audit | User, role, and reference administration |
| Regulatory authority | Records within authorized request | Records within lawful request | Records within authorized request | Regulatory extracts and evidence | None |

**Source:** KB documents [3], [6], [8]. Exact permissions, consent model, authentication factors, segregation-of-duty rules, and regulator access process are OQ-03, OQ-04, and OQ-14.

## 9. Data Requirements and Dictionary

| Entity | Required business content | Owner / source | Quality or control need |
|---|---|---|---|
| Party | Identity, type, contact, status, relationships | Operations / party sources | Deduplication, effective status, access control |
| Employer | Legal identity, classifications, payroll, obligations | Employer / policy operations | Completeness and period-based history |
| Employee/claimant | Employment, contact, incident relationship, benefit recipient details | Employer/claimant | Minimum necessary access and identity validation |
| Provider | Identity, service type, credentials, authorization | Provider / operations | Qualification and authorization evidence |
| Policy | Number, terms, period, jurisdiction, status | Policy operations | Versioning and effective-date integrity |
| Coverage/endorsement | Coverage, exclusions, limits, conditions, precedence | Policy operations | Controlled supersession and document evidence |
| Claim/FNOL | Claimant, employer, incident, policy candidate, jurisdiction, status | Claimant/employer/intake | Required fields, duplicate detection, timestamps |
| Investigation/evaluation | Activities, evidence, findings, decision, reason | Adjuster/claims team | Complete chronology and authority |
| Medical/rehabilitation | Treatment, provider, authorization, disability data | Authorized provider/claims team | Restricted access and privacy controls |
| Benefit/reserve/payment | Category, amount, period, approval, disbursement, reconciliation | Claims/finance | Financial accuracy, history, authority |
| Dispute/settlement | Parties, forum, offers, authority, agreement, outcome | Claims/legal | Evidence and approval traceability |
| Document/communication | Content, version, classification, recipient, timestamps | All authorized users | Retrieval, retention, legal hold |
| Audit event | Actor, action, object, before/after, time, reason | Application | Tamper resistance and reviewability |
| Regulatory filing | Jurisdiction, period, data version, approval, status, evidence | Compliance | Filing traceability and correction history |

Required field lists, validation rules, ownership model, data classification taxonomy, and retention schedule are not provided. See OQ-01, OQ-02, OQ-09, and OQ-11.

## 10. Integration and Interfaces

The following are business integration needs, not technical interface designs:

| External party/system | Business purpose | Direction and data | Frequency / trigger | Owner / status |
|---|---|---|---|---|
| Policy and underwriting records | Confirm policy, coverage, endorsements, payroll, classification, and premium facts. | Read policy and financial data; write approved changes where applicable. | FNOL, policy change, periodic reconciliation. | Policy operations; system not named. |
| Finance/payment service | Execute and reconcile benefits, provider payments, and settlements. | Outbound approved payment; inbound status, failure, reversal, reconciliation. | Payment request and status events. | Finance operations; provider not named. |
| Medical/rehabilitation providers | Receive treatment, medical evidence, invoices, and authorization information. | Inbound provider data; outbound authorized requests/status. | Claim investigation and benefit activity. | Claims operations; interface not named. |
| Identity/access service | Authenticate users and apply role status. | Inbound identity/status; outbound provisioning or deprovisioning as applicable. | Login and access changes. | Access administration; service not named. |
| Regulatory authority | Submit required reports and retain filing evidence. | Outbound filing; inbound acknowledgment/rejection/correction. | Jurisdiction-specific schedule. | Compliance; authority and schedule not named. |
| Communication service | Send permitted claim, policy, payment, and workflow notifications. | Outbound notices; inbound delivery status. | Business event. | Operations; channel/provider not named. |

Integration contracts, data formats, service levels, error handling, and ownership agreements are OQ-15.

## 11. Regulatory and Compliance Requirements

| ID | Requirement / obligation | Traceability | Source |
|---|---|---|---|
| COMP-01 | The business process shall support applicable workers' compensation statutes, insurance regulations, policy provisions, and approved forms for each configured jurisdiction. | BR-2.1.1, BR-2.1.3, BR-7.2.1, BR-7.2.2 | KB documents [5], [8] |
| COMP-02 | The claim file shall preserve evidence of investigation, decisions, communications, reserves, payments, and settlement activity for authorized review. | BR-4.1.1, BR-4.1.2, BR-5.1.2, BR-5.1.3, BR-6.1.3 | KB documents [6], [7], [8] |
| COMP-03 | Medical information shall be collected, disclosed, retained, and accessed only under applicable authorization and privacy requirements. | BR-4.2.1, BR-6.1.1; NFR-SEC-01 | KB document [3] |
| COMP-04 | The business shall maintain audit evidence sufficient to demonstrate the history of material claim and policy activity. | BR-6.1.3, BR-7.2.1; NFR-AUD-01 | KB documents [6], [8] |
| COMP-05 | Regulatory reports shall be prepared and retained with jurisdiction, period, data version, approval, status, and submission evidence once filing rules are defined. | BR-7.2.2 | KB document [8]; jurisdiction details not provided |

Applicable jurisdictions, laws, privacy regime, benefit-payment deadlines, retention periods, legal-hold rules, licensing rules, approved forms, and reporting schedules are not provided. These are blocking inputs, not assumptions.

## 12. Non-Functional Requirements

| ID | Category | Requirement | Measure / gap | Source |
|---|---|---|---|---|
| NFR-PERF-01 | Performance | The application shall support timely creation, retrieval, assignment, decision, payment-status, and report operations for authorized users. | Response-time and report-generation targets are OQ-07. | User's message; Information not provided |
| NFR-SEC-01 | Security | The application shall enforce role-based, least-privilege access to personal, medical, policy, claim, financial, and regulatory data; access changes shall take effect when status changes. | Authentication factors, encryption, session controls, and review frequency are OQ-03 and OQ-14. | KB documents [3], [6], [8] |
| NFR-AVAIL-01 | Availability | The application shall support availability and recovery appropriate to claims, payment, and regulatory operations. | Availability, recovery time, recovery point, maintenance, and business continuity targets are OQ-13. | User's message; Information not provided |
| NFR-COMP-01 | Compliance | The application shall support configured jurisdiction-specific workers' compensation and insurance obligations, reporting, approved forms, privacy requirements, and record preservation. | Jurisdictions and obligations are OQ-04, OQ-06, OQ-09, and OQ-12. | KB documents [5], [6], [8] |
| NFR-UX-01 | Usability and accessibility | The application shall provide role-appropriate workflows and accessible presentation for authorized web users. | Accessibility conformance level, supported browsers, languages, and channels are OQ-16. | User's message; Information not provided |
| NFR-AUD-01 | Auditability | The application shall record actor, action, object, timestamp, and relevant before/after values for material claim, policy, financial, access, configuration, and reporting events. | Immutability, clock standard, export format, and retention duration are OQ-09 and OQ-11. | KB documents [6], [8] |
| NFR-DATA-01 | Data quality and retention | The application shall preserve record relationships, version history, classification, retrieval, and authorized disposition for business and regulatory records. | Required field rules, data-quality thresholds, retention schedule, and deletion process are OQ-01, OQ-02, OQ-09, and OQ-11. | KB documents [3], [6], [8] |

## 13. Assumptions

| ID | Assumption | Basis and validation need |
|---|---|---|
| A-01 | The initial product is a web application for internal and external authorized users rather than a mobile-native product. | User requested a web application; confirm supported channels in OQ-16. |
| A-02 | Workers' compensation claims may include both injury and occupational illness reports. | Domain sources refer to injuries and diseases; confirm product scope with business owner. |
| A-03 | The application will require configurable rules by jurisdiction rather than one universal statutory rule set. | Sources identify state-level variation; confirm jurisdictions in OQ-04. |
| A-04 | Existing authoritative systems or external services may supply policy, payment, identity, medical, and regulatory data. | Domain workflow requires these data exchanges; named systems are not provided and must be confirmed in OQ-15. |
| A-05 | The insurer or operating organization owns decisions about authority, privacy, retention, and reporting configuration. | Stakeholder ownership was not explicitly supplied; confirm accountable decision owners.

## 14. Dependencies

| Dependency | Business impact | Owner | Status / required decision |
|---|---|---|---|
| Jurisdictional workers' compensation statutes and regulator rules | Determines coverage, benefits, deadlines, forms, licensing, reporting, and retention. | Compliance/legal | Not provided; OQ-04. |
| Policy and underwriting source data | Enables policy matching and premium/coverage accuracy. | Policy operations | System and ownership not provided; OQ-15. |
| Finance/payment capability | Enables benefit and settlement disbursement and reconciliation. | Finance operations | Provider and control model not provided; OQ-15. |
| Medical/provider data and authorization process | Enables medical evaluation and benefit administration. | Claims/medical operations | Interface and authorization policy not provided; OQ-03, OQ-15. |
| Identity and access administration | Enables role-based protection of sensitive records. | Security/access administration | Control requirements not provided; OQ-03, OQ-14. |
| Regulatory reporting authority and submission channel | Enables compliant filing and evidence retention. | Compliance | Jurisdiction, format, schedule not provided; OQ-12, OQ-15. |
| Business owners for claims, finance, compliance, privacy, and operations | Resolves policy conflicts and approves thresholds. | Executive sponsor | Named individuals and governance not provided. |

## 15. Risks

| Risk | Category | Impact | Likelihood | Mitigation |
|---|---|---|---|---|
| Jurisdictional rules are not defined. | Compliance | Incorrect coverage, benefits, deadlines, forms, or reports. | High | Confirm jurisdictions and have compliance/legal approve configurable rules before build. |
| Medical and personal data is exposed to unauthorized users. | Compliance / Operational | Privacy harm, regulatory action, and loss of trust. | High | Enforce least privilege, authorization, audit review, and minimum-necessary reporting. |
| Incomplete or conflicting claim evidence leads to unfair or delayed decisions. | Business / Compliance | Incorrect benefit decisions and disputes. | Medium | Required intake fields, evidence tracking, documented rationale, and exception escalation. |
| Policy data is stale or incorrectly versioned. | Business | Incorrect coverage and premium decisions. | Medium | Versioned policy records, effective-date validation, reconciliation, and owner accountability. |
| Payment or finance dependency is unavailable. | Operational | Delayed benefits, provider payments, or settlements. | Medium | Queue exceptions, reconcile status, and define continuity targets under OQ-13. |
| Reporting data is incomplete or inconsistent. | Compliance / Business | Missed filings and poor management decisions. | Medium | Data ownership, reconciliation, report versioning, approval, and evidence retention. |
| No migration or cutover strategy is defined if legacy data exists. | Operational | Loss of history or delayed adoption. | Unknown | Determine whether legacy systems exist and define migration scope if applicable. |

## 16. Open Questions

| ID | Question | Decision owner | Blocks |
|---|---|---|---|
| OQ-01 | Which jurisdictions and lines of workers' compensation business are in the initial release? | Executive sponsor / Compliance | BR-2.1.1, BR-2.1.3, BR-3.1.3, BR-7.2.2, NFR-COMP-01 |
| OQ-02 | What mandatory fields, validation rules, duplicate criteria, and data-quality thresholds apply to each core entity? | Product owner / Operations | BR-1.1.1, BR-3.1.1, NFR-DATA-01 |
| OQ-03 | What privacy regime, medical-record authorization model, consent evidence, and role restrictions apply? | Privacy officer / Legal | BR-4.2.1, BR-6.1.1, NFR-SEC-01 |
| OQ-04 | Which statutory deadlines, benefit formulas, approved forms, adjuster licensing rules, and claims-handling obligations apply by jurisdiction? | Compliance / Legal | BR-1.1.4, BR-2.1.3, BR-3.2.3, BR-7.2.2, NFR-COMP-01 |
| OQ-05 | What policy-match and coverage-review outcomes and service targets are required? | Policy operations / Claims leadership | BR-2.1.4, NFR-PERF-01 |
| OQ-06 | What policy lifecycle states, cancellation rules, rate/form approvals, and reporting periods must be supported? | Policy operations / Compliance | BR-2.1.1, BR-2.1.3, BR-7.2.2, NFR-COMP-01 |
| OQ-07 | What response-time and batch-report performance targets apply by role and operation? | Operations / Product owner | NFR-PERF-01, BR-3.1.2, BR-7.1.1 |
| OQ-08 | What acknowledgment, contact, assignment, payment, escalation, and filing deadlines apply, and how are business holidays handled? | Claims leadership / Compliance / Finance | BR-3.2.1, BR-3.2.3, BR-5.1.3, BR-7.2.2, NFR-PERF-01 |
| OQ-09 | What retention schedules, legal-hold triggers, disposition approvals, and reopening rules apply to claim, medical, policy, payment, and audit records? | Legal / Compliance / Records management | BR-4.2.1, BR-6.1.1, BR-6.1.3, NFR-AUD-01, NFR-DATA-01 |
| OQ-10 | What reserve, payment, settlement, and approval authority thresholds apply by role and claim type? | Claims leadership / Finance | BR-5.1.2, BR-5.2.1, BR-5.2.2 |
| OQ-11 | What audit-log immutability, clock, export, retrieval, and evidence-retention standards are required? | Compliance / Internal audit / Security | BR-6.1.3, BR-7.2.1, NFR-AUD-01, NFR-DATA-01 |
| OQ-12 | Which regulatory reports are required, in what format and frequency, through which submission channels, and with what correction process? | Compliance | BR-7.2.2, NFR-COMP-01 |
| OQ-13 | What availability, disaster recovery, business continuity, support hours, incident response, and operational SLAs apply? | Operations / Technology governance | BR-8.1.4, NFR-AVAIL-01 |
| OQ-14 | What authentication, access review, segregation of duties, encryption, session, and privileged-access controls are required? | Security / Privacy / Compliance | NFR-SEC-01, Section 8 |
| OQ-15 | Which policy, finance/payment, medical/provider, identity, communication, and regulator systems must integrate, and what data contracts and owners apply? | Product owner / Enterprise operations | Section 10; BR-5.1.3; BR-7.2.2 |
| OQ-16 | Which user channels, browsers, accessibility conformance level, languages, time zones, and notification channels are required? | Product owner / Operations | NFR-UX-01; Scope |
| OQ-17 | Does a legacy application or data source exist, and is migration, coexistence, or cutover required? | Operations / Technology governance | Data Migration and Cutover module; Dependencies |
| OQ-18 | Who is the executive sponsor and who owns final decisions for claims, policy, finance, privacy, compliance, and operations? | Executive sponsor | Stakeholders; all unresolved governance items |

## 17. Requirements Traceability

| Objective | BR ID(s) | Source |
|---|---|---|
| OBJ-01 | BR-1.1.1, BR-1.1.2, BR-3.1.1, BR-3.1.2, BR-3.2.1, BR-3.2.2, BR-4.1.1, BR-4.1.2, BR-5.2.2, BR-8.1.3 | User's message; KB documents [5], [6], [7], [8] |
| OBJ-02 | BR-3.2.3, BR-4.1.1, BR-4.1.2, BR-4.1.3, BR-5.1.3, BR-6.1.2, BR-7.1.1 | KB documents [6], [7] |
| OBJ-03 | BR-1.1.1, BR-1.1.3, BR-2.1.1, BR-2.1.2, BR-2.1.3, BR-2.1.4, BR-7.1.2 | KB documents [5], [8] |
| OBJ-04 | BR-1.1.1, BR-4.2.1, BR-6.1.1, BR-6.1.3, BR-8.1.1 | KB documents [3], [6], [8] |
| OBJ-05 | BR-2.1.4, BR-4.1.3, BR-4.2.2, BR-5.1.1, BR-5.1.2, BR-5.1.3, BR-5.2.1, BR-5.2.2, BR-7.1.2 | KB documents [5], [6], [7], [8] |
| OBJ-06 | BR-6.1.3, BR-7.1.1, BR-7.1.2, BR-7.1.3, BR-7.2.1, BR-7.2.2, BR-8.1.3, BR-8.1.4 | KB documents [5], [6], [7], [8] |

## 18. References

1. User request: “Execute a complete end-to-end, single-pass SDLC for a Workers' Compensation Insurance Management web application.”
2. [5] Chapter 9 — Workers Compensation and Employers Liability Insurance.pdf (knowledge-base document).
3. [6] Chapter 6 — Claims.pdf (knowledge-base document).
4. [7] Chapter 6 — Claims.pdf, basics edition (knowledge-base document).
5. [8] Chapter 9 — Insurance Policies.pdf (knowledge-base document).
6. [3] AINS102-Ch-1 — Personal Insurance Overview.pdf (knowledge-base document; used for medical-record authorization/privacy context).
7. [8] Chapter 7 — Risk Management.pdf (knowledge-base document; used for regulatory/audit/risk context).

No intake documents or upstream workflow artifacts were available.
