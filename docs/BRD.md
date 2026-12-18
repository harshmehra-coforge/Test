# Business Requirements Document

## 1. Document Control

| Field | Value |
|---|---|
| Title | Workers' Compensation Insurance Management Web Application |
| Version | 1.0 |
| Date | 2026-12-18 |
| Author | Business Analyst Agent |
| Status | Draft |
| Source context | User request; no intake documents or upstream artifacts were provided |
| Document approach | Complexity tier M with six business capabilities. Adaptive modules included: Current and Future State (the request implies a new end-to-end application), Data Requirements and Dictionary (insurance, claims, payment, and sensitive medical data), Integration and Interfaces (payroll, regulatory, billing/CRM dependencies identified by KB), Regulatory and Compliance (jurisdiction-specific obligations), Security, Roles, and Access (multiple operational roles and sensitive information), Process Flows and State Models (policy and claim lifecycles), Reporting and Analytics (compliance and operational reporting), Support, SLA, and Operations (operational ownership is needed for a production web application), and Glossary. Localization and Multi-Region is represented through jurisdictional configuration because workers' compensation rules vary by state/jurisdiction. Data Migration and Cutover, Cost-Benefit, and Transition/Training are omitted because no source states migration, quantified funding, or organisational change. |

## 2. Executive Summary

### 2.1 Problem

The business requires a web application to manage the end-to-end workers' compensation insurance lifecycle, including employer enrollment, policy administration, premium rating, claims intake and adjudication, benefits payments, and compliance reporting. No detailed process, jurisdiction, service-level, or integration specification was supplied.

### 2.2 Business Value

The application is intended to give insurers and participating employers a controlled way to maintain coverage information, process claims, administer statutory benefits, calculate and reconcile premiums, preserve auditable records, protect sensitive claimant data, and produce jurisdiction-specific reports. These outcomes are derived from the user request and the referenced workers' compensation and claims knowledge sources.

### 2.3 Capability Overview

1. Employer Enrollment and Account Management
2. Policy Administration
3. Premium Rating and Audit
4. Claims Intake and Adjudication
5. Benefits and Payment Administration
6. Compliance, Reporting, and Audit

## 3. Business Objectives and KPIs

| ID | Objective | KPI / measure | Baseline / target | Source |
|---|---|---|---|---|
| OBJ-01 | Establish a complete and accurate employer and policy record for every covered operation. | Completeness and accuracy of required employer, jurisdiction, and policy data | Information not provided | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| OBJ-02 | Support accurate premium determination and post-period reconciliation. | Accuracy of rated and audited premium against approved rating inputs | Information not provided | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| OBJ-03 | Process claims consistently from first notice through resolution. | Claim acknowledgment, assignment, investigation, adjudication, and closure status | Jurisdiction-specific measures not provided | User request; KB: [6] Chapter 6_Claims.pdf |
| OBJ-04 | Administer benefits accurately and in accordance with applicable law. | Timeliness and accuracy of medical, rehabilitation, and wage/disability benefit payments | Statutory thresholds and targets not provided | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| OBJ-05 | Demonstrate compliance and maintain trustworthy records. | Required reports submitted; audit trail completeness; privacy incidents | Jurisdictional measures and retention periods not provided | User request; KB: [6] Chapter 6_Claims.pdf; [7] Chapter 9_Insurance Policies.pdf |
| OBJ-06 | Enable role-appropriate, secure access to operational information. | Unauthorized access events and access review completion | Information not provided | User request; KB: [6] Chapter 6_Claims.pdf |

## 4. Stakeholders

| Role | Responsibility | Decision or input ownership | Source |
|---|---|---|---|
| Insurer business owner | Owns product scope, operating model, and prioritization | Business priorities and policy lifecycle decisions | User request; Information not provided |
| Underwriting / policy operations | Enrolls employers, maintains policies, endorsements, and coverage information | Eligibility, classification, policy record decisions | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Employer / employer administrator | Supplies business, payroll, operational-state, and incident information | Employer data and coverage-related submissions | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Premium auditor / finance operations | Reviews payroll, rating inputs, audits, invoices, and adjustments | Premium calculation and reconciliation decisions | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Claims representative / adjuster | Receives, investigates, documents, reserves, adjudicates, and resolves claims | Claim coverage, liability, reserve, and resolution decisions | KB: [6] Chapter 6_Claims.pdf |
| Benefits / payment operations | Processes medical, rehabilitation, wage replacement, and disability benefits | Payment authorization and payment status decisions | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Compliance / regulatory reporting | Maintains jurisdiction rules and submits required reports | Reporting content, frequency, and regulatory evidence | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf; KB search result on jurisdiction-specific compliance |
| Privacy / security administrator | Controls access to sensitive personal and medical information | Role permissions, access review, privacy controls | KB search result on record retention and privacy |
| Application operations / support | Monitors service, integrations, incidents, and support | Operational procedures and service targets | Information not provided |
| Regulators / advisory organizations | Receive mandated reports and may review records | Regulatory requirements and audit findings | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |

## 5. Scope

### 5.1 In Scope

- Employer onboarding and maintenance of employer, payroll, business type, risk classification, and operating-jurisdiction information.
- Policy issuance, renewal, endorsement, cancellation, coverage-period management, declarations/information-page records, and policy document management.
- Premium rating using payroll, job classifications, rates, experience modification, discounts, and other approved rating adjustments; final premium audit and adjustment.
- First Notice of Loss (FNOL), coverage verification, claim assignment, investigation, documentation, reserves, adjudication, communications, and resolution.
- Medical, rehabilitation, wage replacement, and disability benefit administration and payment history.
- Jurisdiction-aware compliance reporting, record retention, privacy protection, audit trails, and operational reporting.
- Role-based access for employers, insurer operations, claims representatives, finance, compliance, security, and support personnel.
- Business-level integrations with payroll providers, billing/finance, CRM, and regulatory/advisory data sources where approved.

### 5.2 Out of Scope

- Definition of a particular country's, state's, or jurisdiction's statutory thresholds, filing deadlines, benefit schedules, or retention periods; these were not provided.
- Selection or design of technical architecture, programming languages, cloud services, database technology, or deployment topology.
- Underwriting strategy beyond capturing and applying approved classification and rating inputs.
- Medical provider network management, clinical decision support, or medical diagnosis.
- Legal advice or determination of legal liability outside the insurer's documented claims adjudication process.
- Payment processor selection and banking settlement design.
- Historical data migration and system decommissioning planning.
- Quantified ROI, budget, staffing model, or implementation schedule.
- User stories, acceptance criteria, backlog items, or implementation tasks.

## 6. Capability Requirements

### 6.1 Employer Enrollment and Account Management

**Purpose and business value:** Establish and maintain the employer information needed to determine applicable coverage, classifications, and jurisdictional obligations, supporting OBJ-01 and OBJ-06.

**Actors:** Employer administrator, underwriting/policy operations, compliance, security administrator.

#### 6.1.1 Employer Profile and Coverage Locations

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-1.1.1 | The application shall allow an authorized employer administrator or insurer operator to create and maintain an employer profile containing legal identity, business type, contact details, payroll estimates, risk classifications, and all operating states or jurisdictions. | Complete employer and location information is required to establish applicable coverage and regulatory treatment. | Must | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| BR-1.1.2 | The application shall validate that each employer submission identifies the jurisdictions in which covered operations occur before the submission can be used for policy processing. | Coverage and policy obligations depend on the states or jurisdictions where the employer operates. | Must | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| BR-1.1.3 | The application shall allow authorized users to submit supporting employer documents and retain their association with the employer record. | Supporting evidence is needed for review and audit. | Should | User request; KB search result on record retention and audit trail |

**Business rules**

- **BU-1.1:** IF an employer operates in a jurisdiction not present in its maintained profile, THEN the application shall prevent the affected policy transaction from being finalized until the jurisdiction is reviewed. (KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf)
- **BU-1.2:** IF a user lacks employer-maintenance permission, THEN the application shall deny creation or modification of employer master data. (User request; Information not provided for detailed permission matrix)

**Data:** Employer, legal entity, contacts, business type, payroll estimate, risk classification, operating jurisdiction, supporting document, user/account, change history.

**Exceptions and edge cases:** Duplicate employer identity; missing jurisdiction; invalid payroll value; employer document unavailable; conflicting employer data from an external source.

**Capability NFRs:** NFR-SEC-01, NFR-DATA-01, NFR-AUD-01. Required validation thresholds and duplicate-matching rules are Open Questions OQ-01 and OQ-02.

**Dependencies and open points:** Policy Administration (6.2); jurisdiction configuration; identity and access management; OQ-01, OQ-02.

### 6.2 Policy Administration

**Purpose and business value:** Manage the policy lifecycle and preserve the policy terms used for premium, coverage, claims, and compliance decisions, supporting OBJ-01, OBJ-03, and OBJ-05.

**Actors:** Underwriting/policy operations, employer administrator, compliance, claims representative.

#### 6.2.1 Policy Lifecycle and Documents

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-2.1.1 | The application shall allow authorized policy operations users to create, issue, renew, endorse, cancel, and maintain workers' compensation policy records with effective dates, expiration dates, insured employer, covered jurisdictions, classifications, and status. | A controlled policy lifecycle is necessary for accurate coverage and downstream claims decisions. | Must | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| BR-2.1.2 | The application shall generate or store policy information-page/declarations records containing the insured, coverage period, and applicable states or jurisdictions. | The declarations record communicates the principal coverage facts and supports verification. | Must | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| BR-2.1.3 | The application shall retain policy endorsements, cancellation records, and related documents with effective dates and an auditable change history. | Changes to coverage must be reconstructable for claims and regulatory review. | Must | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf; KB search result on audit trail |

**Business rules**

- **BU-2.1:** IF a policy transaction changes a covered jurisdiction or effective coverage period, THEN the application shall preserve the prior version and make the effective version identifiable. (KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf)
- **BU-2.2:** IF a claim is presented for a date or jurisdiction not covered by the applicable policy record, THEN the application shall flag the coverage discrepancy for claims review. (KB: [6] Chapter 6_Claims.pdf)

**Data:** Policy, policy version, declaration/information page, endorsement, cancellation, jurisdiction, classification, coverage period, document, status, effective event.

**Exceptions and edge cases:** Overlapping policy periods; missing endorsement effective date; cancellation backdating request; jurisdiction omitted from declarations; unavailable policy document.

**Capability NFRs:** NFR-AUD-01, NFR-DATA-01, NFR-COMP-01. Jurisdictional policy language and permitted backdating rules are Open Questions OQ-03 and OQ-04.

**Dependencies and open points:** Employer Enrollment (6.1); Premium Rating (6.3); Claims (6.4); regulatory rule configuration; OQ-03, OQ-04.

### 6.3 Premium Rating and Audit

**Purpose and business value:** Calculate, explain, and reconcile premium using approved payroll and rating inputs, supporting OBJ-02 and OBJ-05.

**Actors:** Premium auditor, finance operations, underwriting/policy operations, employer administrator.

#### 6.3.1 Rating and Reconciliation

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-3.1.1 | The application shall calculate an estimated premium using payroll, job classification, rate per $100 of payroll, and applicable approved rating adjustments. | Workers' compensation premium is primarily derived from payroll and classification-based rates. | Must | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| BR-3.1.2 | The application shall record the rating inputs, factors, version, resulting premium, and calculation date for each premium calculation. | Explainability and reproducibility are needed for review, reconciliation, and audit. | Must | User request; KB search result on audit trail |
| BR-3.1.3 | The application shall support final premium audits using actual payroll and shall record resulting adjustments against the policy or billing record. | Final audits reconcile estimated premium with actual exposure. | Must | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| BR-3.1.4 | The application shall allow authorized users to review and resolve rating-input exceptions before a premium result is finalized. | Incorrect or incomplete payroll and classification inputs can produce inaccurate premium. | Should | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |

**Business rules**

- **BU-3.1:** IF payroll or classification inputs are incomplete or invalid, THEN the application shall not mark the calculation as final and shall identify the missing or invalid inputs. (KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf)
- **BU-3.2:** IF an approved experience modification, premium discount, merit/schedule adjustment, rate deviation, or dividend-plan factor applies, THEN the application shall include the factor in the calculation record and preserve its source or approval reference. (KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf)

**Data:** Payroll estimate, actual payroll, job classification, rate, experience modification, discount, adjustment, rating plan, calculation, audit, premium adjustment, approval.

**Exceptions and edge cases:** Payroll provider unavailable; classification conflict; missing rate; revised rating factor after calculation; negative or implausible payroll; disputed audit.

**Capability NFRs:** NFR-AUD-01, NFR-DATA-01, NFR-PERF-01. Calculation response and batch-volume targets are Open Question OQ-05.

**Dependencies and open points:** Employer profile; policy record; payroll provider; billing/finance system; approved rating data; OQ-05.

### 6.4 Claims Intake and Adjudication

**Purpose and business value:** Capture and manage claims from First Notice of Loss through investigation and resolution, supporting OBJ-03, OBJ-04, and OBJ-05.

**Actors:** Employer administrator, claimant or authorized reporter, claims representative/adjuster, compliance, medical/benefits operations.

#### 6.4.1 FNOL, Coverage, and Assignment

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-4.1.1 | The application shall allow an authorized reporter to submit a First Notice of Loss containing the incident, injured employee, employer, date, location, circumstances, and available supporting information. | A complete initial notice enables timely claim handling and coverage review. | Must | User request; KB: [6] Chapter 6_Claims.pdf |
| BR-4.1.2 | The application shall acknowledge receipt of a submitted claim and provide a unique claim identifier and current status. | Parties need evidence that the claim entered the process and a reference for communication. | Must | User request; KB: [6] Chapter 6_Claims.pdf |
| BR-4.1.3 | The application shall identify the potentially applicable policy and present coverage discrepancies for review based on employer, date, and jurisdiction. | Coverage verification is a required first step in claims handling. | Must | KB: [6] Chapter 6_Claims.pdf |
| BR-4.1.4 | The application shall assign a claim to an authorized claims representative and retain the assignment history. | Claims must be handled by accountable personnel with appropriate authority. | Must | KB search result on jurisdiction-specific compliance |

#### 6.4.2 Investigation, Adjudication, and Resolution

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-4.2.1 | The application shall allow the claims representative to record investigation activities, communications, evidence, coverage analysis, liability analysis, and claim status changes. | Objective, complete claim documentation supports consistent decisions and regulatory review. | Must | KB: [6] Chapter 6_Claims.pdf; KB search result on record retention and audit trail |
| BR-4.2.2 | The application shall support recording claim reserves and reserve changes with the responsible user, date, reason, and approval status. | Adequate reserves support financial stability and claims governance. | Must | KB search result on jurisdiction-specific compliance |
| BR-4.2.3 | The application shall support an adjudication outcome of approved, partially approved, denied, or otherwise jurisdiction-permitted outcome, with rationale and supporting evidence. | The business must document why benefits are or are not payable. | Must | KB: [6] Chapter 6_Claims.pdf; KB: [7] Chapter 9_Insurance Policies.pdf |
| BR-4.2.4 | The application shall support claim closure while preserving the complete claim file, final outcome, unresolved obligations, and closure date. | Closed claims remain relevant to audits, disputes, and reporting. | Must | KB search result on record retention and audit trail |

**Business rules**

- **BU-4.1:** IF a claim is received, THEN the application shall perform or support policy coverage verification before the claim is finalized for adjudication. (KB: [6] Chapter 6_Claims.pdf)
- **BU-4.2:** IF the claim requires a jurisdiction-specific action or report, THEN the application shall identify the applicable jurisdiction rule and prevent closure while mandatory action remains incomplete. (KB search result on jurisdiction-specific compliance)
- **BU-4.3:** IF an assigned claims representative is not authorized or licensed for the applicable jurisdiction, THEN the application shall prevent assignment finalization or escalate the exception. (KB search result on jurisdiction-specific compliance)

**Data:** Claim, FNOL, claimant/injured employee, incident, policy match, coverage analysis, evidence, communication, diary/status note, adjuster assignment, reserve, adjudication, denial rationale, closure.

**Exceptions and edge cases:** Duplicate FNOL; missing injury or incident data; no matching policy; multiple potentially matching policies; unavailable external policy data; disputed liability; claimant privacy restriction; unlicensed adjuster; claim reopened after closure.

**Capability NFRs:** NFR-SEC-01, NFR-AUD-01, NFR-COMP-01, NFR-PERF-01. Statutory acknowledgment and processing deadlines are Open Question OQ-06.

**Dependencies and open points:** Policy Administration (6.2); Benefits (6.5); jurisdiction rule set; document storage; communications; OQ-06, OQ-07.

### 6.5 Benefits and Payment Administration

**Purpose and business value:** Administer authorized benefits and payment history accurately and in accordance with applicable workers' compensation law, supporting OBJ-04 and OBJ-05.

**Actors:** Benefits/payment operations, claims representative, finance operations, claimant, employer administrator.

#### 6.5.1 Benefit Determination and Payment

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-5.1.1 | The application shall allow authorized users to record approved benefit types, including medical, rehabilitation, wage replacement, and disability income benefits, against an adjudicated claim. | Workers' compensation benefits include multiple statutory categories that must be tracked distinctly. | Must | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| BR-5.1.2 | The application shall support disability classifications, including temporary total, temporary partial, permanent partial, and permanent total, when applicable to the governing jurisdiction. | Disability classification affects benefit administration and duration. | Must | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| BR-5.1.3 | The application shall record payment authorization, amount, benefit type, payee, date, status, and payment history for each benefit transaction. | Complete payment records support accurate administration, reconciliation, and audit. | Must | User request; KB search result on record retention and audit trail |
| BR-5.1.4 | The application shall identify benefit transactions that require review because of missing authorization, exceeded jurisdictional limits, conflicting claim status, or payment failure. | Exception visibility reduces incorrect or delayed payments. | Must | User request; jurisdictional thresholds not provided |

**Business rules**

- **BU-5.1:** IF a benefit is not supported by an approved claim outcome or authorized adjustment, THEN the application shall prevent payment authorization. (KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf)
- **BU-5.2:** IF benefit eligibility, amount, duration, or classification is governed by jurisdiction-specific statute, THEN the application shall apply the configured jurisdiction rule or route the transaction for authorized review when the rule is unavailable. (KB search result on jurisdiction-specific compliance)

**Data:** Benefit, benefit type, disability classification, eligibility, authorization, amount, payee, payment, payment status, medical expense, rehabilitation expense, wage replacement, reconciliation.

**Exceptions and edge cases:** Claim denied after payment setup; duplicate payment; payment failure; disputed benefit; changed disability classification; statutory maximum or waiting period unknown; payee information mismatch.

**Capability NFRs:** NFR-SEC-01, NFR-AUD-01, NFR-DATA-01. Payment timeliness, payment limits, and reconciliation tolerances are Open Questions OQ-07 and OQ-08.

**Dependencies and open points:** Claims (6.4); billing/finance/payment service; jurisdiction configuration; OQ-07, OQ-08.

### 6.6 Compliance, Reporting, and Audit

**Purpose and business value:** Produce jurisdiction-specific compliance outputs and preserve evidence that policy, claims, payment, privacy, and operational activities were performed appropriately, supporting OBJ-05 and OBJ-06.

**Actors:** Compliance/reporting, claims and policy operations, regulators/advisory organizations, privacy/security administrator, application support.

#### 6.6.1 Reports and Audit Evidence

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| BR-6.1.1 | The application shall generate or export required policy, claim, payment, and progress reports using the applicable jurisdiction, reporting period, and reporting rules. | State and federal obligations require accurate, timely reporting. | Must | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| BR-6.1.2 | The application shall maintain an audit trail for creation, modification, assignment, approval, payment, status, communication, and access events affecting policy, claim, benefit, and report records. | Audit evidence demonstrates compliance and supports dispute or regulatory review. | Must | KB search result on record retention and audit trail |
| BR-6.1.3 | The application shall allow authorized compliance users to retrieve records and supporting evidence for regulatory review without altering the underlying history. | Regulatory reviews require accessible, reliable records. | Must | KB search result on record retention and privacy |
| BR-6.1.4 | The application shall provide operational reporting for policy status, open claims, reserves, benefits, payments, exceptions, and report submission status. | Management needs visibility into operational performance and outstanding obligations. | Should | User request; KB: [6] Chapter 6_Claims.pdf |

**Business rules**

- **BU-6.1:** IF a required report is not complete or submitted, THEN the application shall retain the exception and make it visible to the responsible compliance role. (KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf)
- **BU-6.2:** IF a record is subject to a legal, regulatory, or operational retention requirement, THEN the application shall protect it from unauthorized alteration or deletion for the configured retention period. (KB search result on record retention and privacy)

**Data:** Regulatory rule, report definition, reporting period, submission, submission status, audit event, access event, retention category, compliance exception, operational metric.

**Exceptions and edge cases:** Jurisdiction rule changes; report schema change; submission endpoint unavailable; rejected report; incomplete source data; conflicting retention rules; regulator requests historical version.

**Capability NFRs:** NFR-COMP-01, NFR-AUD-01, NFR-DATA-01, NFR-SEC-01. Reporting deadlines, retention periods, and report formats are Open Questions OQ-09, OQ-10, and OQ-11.

**Dependencies and open points:** All capabilities; regulatory/advisory organizations; reporting interfaces; privacy/security administration; OQ-09 through OQ-11.

## 7. Process Flows and State Models

### 7.1 Policy Lifecycle

| State | Entry condition | Permitted business actions | Exit condition |
|---|---|---|---|
| Draft | Employer and initial policy data are being prepared | Validate, review, revise | Submitted for approval or withdrawn |
| In Review | Policy submission is under operational review | Verify employer, jurisdiction, classification, terms, and documents | Approved, rejected, or returned for correction |
| Active | Policy is issued for an effective coverage period | Maintain, endorse, report, receive claims | Renewed, cancelled, or expired |
| Suspended / Exception | Required information, approval, or compliance action is unresolved | Resolve exception, escalate, document decision | Returned to prior state or cancelled |
| Closed | Policy expired or cancelled and no active transaction remains | Retain, report, audit | Reopened only under authorized policy |

Source: User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf; jurisdiction-specific details are Open Question OQ-03.

### 7.2 Claim Lifecycle

| State | Entry condition | Permitted business actions | Exit condition |
|---|---|---|---|
| FNOL Received | First Notice of Loss submitted | Acknowledge, validate, identify policy | Coverage review started or rejected as invalid |
| Coverage Review | Potential policy identified | Verify policy, date, employer, jurisdiction, and terms | Accepted for investigation, exception, or coverage denial |
| Investigation | Claim assigned to authorized representative | Collect evidence, document communications, evaluate liability, set reserves | Adjudication decision prepared |
| Adjudication | Investigation supports a decision | Approve, partially approve, deny, request additional information | Benefit setup, dispute/escalation, or closure |
| Benefits in Payment | Approved benefits exist | Authorize, issue, reconcile, suspend, or adjust payments | Benefits completed, claim reopened, or closure review |
| Closed | Obligations resolved and closure approved | Retain file, report, respond to audit | Authorized reopening |
| Exception / Dispute | Missing information, conflict, failed payment, or dispute | Escalate, correct, document, and reassess | Return to applicable lifecycle state or close |

Source: User request; KB: [6] Chapter 6_Claims.pdf; jurisdiction-specific details are Open Questions OQ-06 through OQ-08.

## 8. Data Requirements and Dictionary

| Entity | Required business data | Owner | Used by | Source |
|---|---|---|---|---|
| Employer | Legal identity, business type, contacts, payroll, classifications, operating jurisdictions, documents | Employer administrator / policy operations | Enrollment, policy, rating, claims | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Policy | Policy number, insured employer, jurisdictions, coverage period, classifications, status, versions, endorsements, declarations | Policy operations | Rating, claims, reporting | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Premium calculation | Payroll, classification, rate, factors, result, version, date, approval | Premium auditor / finance | Billing, policy, reporting | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Claim | Claim identifier, FNOL, claimant, incident, policy match, jurisdiction, status, evidence, reserve, outcome | Claims representative | Benefits, reporting, audit | KB: [6] Chapter 6_Claims.pdf |
| Benefit and payment | Benefit type, disability classification, eligibility, amount, payee, authorization, payment status, history | Benefits/payment operations | Claims, finance, reporting | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Compliance report | Jurisdiction, report type, period, data set, submission status, rejection/error, evidence | Compliance | Regulators, audit | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Audit event | Actor, role, timestamp, action, affected record, prior value, new value, reason, access context | Security/compliance | Audit, privacy, dispute | KB search result on record retention and audit trail |
| Jurisdiction rule | Jurisdiction, effective dates, applicable policy/claim/benefit/report rule, source, approval | Compliance | All capabilities | KB search result on jurisdiction-specific compliance |

Data classification: claimant personal and medical information is sensitive; access, disclosure, retention, and deletion rules must be confirmed for the selected jurisdictions (OQ-10 and OQ-11).

## 9. Integration and Interfaces

| External party/system | Business purpose | Direction | Data exchanged | Frequency / trigger | Owner | Source |
|---|---|---|---|---|---|---|
| Payroll provider | Obtain payroll estimates or actual payroll for rating and audit | Inbound | Employer, payroll period, classification, payroll amount | Scheduled or on-demand; frequency not provided | Premium operations | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Billing / finance system | Reconcile premium, invoices, adjustments, benefit payments, and payment status | Bidirectional | Premium, adjustment, invoice, payment, reconciliation status | Transactional or scheduled; frequency not provided | Finance operations | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| CRM / employer service system | Coordinate employer and service interactions | Bidirectional | Employer identity, contacts, service status, communications | Trigger and frequency not provided | Employer services | KB search result on policy administration |
| Regulatory or advisory data source | Obtain rates, classifications, jurisdiction rules, or submit required reports | Bidirectional | Rates, classifications, rules, policy/claim/report data | Rule update and reporting events | Compliance | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Notification channel | Acknowledge submissions and communicate statuses or exceptions | Outbound | Claim, policy, payment, and exception notices | Event-driven; channels not provided | Operations | User request |

Interface field mappings, authentication, availability, retry, reconciliation, and failure-handling requirements are Information not provided and are covered by OQ-12.

## 10. Regulatory and Compliance

- Workers' compensation policy and claims handling shall be configurable for the statutes and regulations of each jurisdiction in which an employer operates. Source: KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf.
- Policy language, endorsements, coverage details, and benefits shall align with applicable jurisdictional requirements. Source: KB search result on jurisdiction-specific compliance.
- The process shall support timely claim acknowledgment, assignment to appropriately authorized/licensed representatives, required progress reporting, and regulatory submissions. Source: KB search result on jurisdiction-specific compliance.
- Claim files shall retain clear, concise, objective documentation, including diary/status notes and reports, for regulatory review or audit. Source: KB: [6] Chapter 6_Claims.pdf; KB search result on record retention and audit trail.
- Sensitive personal and medical information shall be protected from unauthorized access and disclosure. Source: KB search result on record retention and privacy.
- Specific jurisdiction, country, state, regulator, statutory deadline, retention period, privacy regime, and report format are not provided. The compliance owner must identify the target jurisdictions before configuration and validation (OQ-03, OQ-06, OQ-09, OQ-10, OQ-11).

## 11. Security, Roles, and Access

| Role | Minimum business access | Sensitive data considerations | Source |
|---|---|---|---|
| Employer administrator | Own employer profile, submissions, policy documents, claim notices, permitted status views | Should not access other employers or unrestricted medical details | User request; KB search result on privacy |
| Policy operations | Employer, policy, coverage, jurisdiction, endorsement, and document maintenance | Access limited to operational need | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Premium auditor / finance | Rating inputs, audits, premiums, invoices, payment/reconciliation records | Restrict claimant medical details unless operationally necessary | User request; KB search result on privacy |
| Claims representative | Assigned claims, evidence, communications, reserves, adjudication, benefits | Access to claimant personal and medical information based on assignment and jurisdiction | KB: [6] Chapter 6_Claims.pdf |
| Benefits/payment operations | Approved benefits and payment records | Restrict unrelated claim evidence and employer data | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Compliance/reporting | Cross-functional records needed for reports, retention, and audit | Access and export must be logged | KB search result on record retention and privacy |
| Security administrator | Role and access configuration, access reviews, security events | Must not automatically receive business content access | User request; Information not provided |
| Support/operations | Operational diagnostics and permitted support views | Sensitive data masking rules not provided | Information not provided |

Access must be authorized by role and business need, and access to sensitive personal or medical information must be logged. Exact authentication method, segregation-of-duties rules, access review frequency, masking, and retention are Open Questions OQ-13 through OQ-16.

## 12. Reporting and Analytics

| Report / dashboard | Audience | Business metric or content | Source |
|---|---|---|---|
| Policy portfolio | Policy operations, management | Active, expiring, cancelled, and exception policies by jurisdiction | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Premium and audit | Finance, underwriting, management | Estimated vs audited premium, adjustments, unresolved rating exceptions | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Claims operations | Claims management | Open claims, aging, assignments, reserves, adjudication outcomes, reopened claims | User request; KB: [6] Chapter 6_Claims.pdf |
| Benefits and payments | Benefits, finance, compliance | Benefit types, payments, failures, adjustments, outstanding obligations | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Regulatory compliance | Compliance, management | Required reports, due/submitted/rejected status, exceptions, audit evidence | User request; KB search result on jurisdiction-specific compliance |
| Audit and access | Compliance, privacy, security | Change events, access events, privileged activity, retention exceptions | KB search result on record retention and privacy |

Exact KPI definitions, aggregation rules, export formats, and dashboard refresh times are Open Question OQ-17.

## 13. Non-Functional Requirements

| ID | Category | Requirement | Measure / gap | Source |
|---|---|---|---|---|
| NFR-SEC-01 | Security | The application shall restrict access to policy, claim, benefit, payment, and report information according to authorized role and business need, and shall log access to sensitive personal and medical information. | Exact control standard, authentication, and review frequency are Open Questions OQ-13 and OQ-14. | User request; KB search result on record retention and privacy |
| NFR-SEC-02 | Security | The application shall prevent unauthorized alteration or deletion of retained claim, policy, payment, and audit evidence. | Retention-lock and privileged-access control measures are Open Questions OQ-10 and OQ-15. | KB search result on record retention and audit trail |
| NFR-PERF-01 | Performance | The application shall support timely submission, retrieval, calculation, and status updates for policy, premium, claim, benefit, and report transactions. | Response-time, throughput, concurrency, and batch-volume targets are Information not provided; OQ-05 and OQ-18. | User request; KB search result on policy administration |
| NFR-AVAIL-01 | Availability | The application and its business-critical integrations shall be available during the operating periods required for claims, payments, and compliance work. | Availability percentage, maintenance windows, recovery objectives, and support hours are Information not provided; OQ-19. | User request |
| NFR-COMP-01 | Compliance | The application shall apply the applicable jurisdiction's policy, claims, benefit, reporting, privacy, and retention rules based on configured effective dates. | Target jurisdictions, legal sources, statutory deadlines, and retention periods are Information not provided; OQ-03, OQ-06, OQ-09, OQ-10, and OQ-11. | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf; KB search result on jurisdiction-specific compliance |
| NFR-UX-01 | Experience | The application shall provide role-appropriate workflows that allow employers, policy operations, claims representatives, finance, benefits, and compliance users to complete their assigned business activities without access to unrelated records. | Accessibility standard, supported browsers/devices, and usability measures are Information not provided; OQ-20. | User request |
| NFR-AUD-01 | Auditability | The application shall maintain an attributable, time-stamped history of material record changes, decisions, approvals, payments, submissions, communications, and access events. | Required event fields are defined in the data dictionary; retention period and immutability measure are OQ-10 and OQ-15. | KB search result on record retention and audit trail |
| NFR-DATA-01 | Data quality | The application shall validate required fields, preserve source and version information for rating and jurisdiction rules, and identify incomplete or conflicting data before finalization of dependent transactions. | Validation catalog, tolerances, and reconciliation thresholds are Information not provided; OQ-01, OQ-02, OQ-05, and OQ-12. | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |

## 14. Assumptions

| ID | Assumption | Basis and impact |
|---|---|---|
| ASM-01 | The application is intended for an insurer or insurance administrator serving employer accounts and claims operations. | The user requested workers' compensation insurance management; the operating entity was not explicitly named. Validate with business owner. |
| ASM-02 | The initial product should support more than one jurisdiction through configurable rules, even though target jurisdictions are not specified. | Workers' compensation obligations vary by jurisdiction according to KB sources. This affects data, compliance, and testing. |
| ASM-03 | External payroll, finance/billing, CRM, and regulatory/advisory sources may be available for integration. | KB identifies these integration needs; no named systems or contracts were provided. |
| ASM-04 | Claimant personal and medical information is sensitive and requires restricted access and auditability. | Supported by claims/privacy KB sources. |
| ASM-05 | The application must preserve historical versions of policy, rating, claim, payment, and compliance records. | Needed for audit and regulatory review; supported by KB audit-trail guidance. |

## 15. Dependencies

| Dependency | Type | Owner | Impact if unavailable | Source |
|---|---|---|---|---|
| Target jurisdiction and legal rule catalog | Approval / data | Compliance and legal | Cannot finalize statutory rules, deadlines, benefit limits, reports, or retention | Information not provided; KB jurisdiction search |
| Employer and payroll data | Data / external system | Employer and premium operations | Enrollment and premium rating may be incomplete | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Approved rates, classifications, and rating factors | Data / governance | Underwriting and compliance | Premium cannot be finalized | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Policy and claims operating procedures | Process / approval | Business owner and operations | Workflow and permissions may not align to actual practice | Information not provided |
| Billing, payment, and reconciliation capability | External system | Finance operations | Premium and benefit transactions cannot reconcile | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Regulatory/advisory reporting channels | External system / compliance | Compliance | Required reports may be delayed or rejected | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Identity, role, and privacy governance | Security / approval | Security and privacy owners | Sensitive data may be exposed or improperly changed | KB search result on record retention and privacy |

## 16. Risks

| Risk | Category | Impact | Likelihood | Mitigation |
|---|---|---|---|---|
| Jurisdictional rules are incomplete or change during delivery. | Compliance | Incorrect coverage, benefits, reporting, or retention behavior. | High | Confirm target jurisdictions and establish governed rule ownership, effective dating, and change review. |
| Payroll, policy, or regulatory integrations are unavailable or inconsistent. | Operational | Rating, coverage verification, and reporting delays or inaccuracies. | Medium | Define interface ownership, validation, reconciliation, retry, and manual exception procedures. |
| Sensitive claimant or medical information is overexposed. | Compliance | Privacy breach, regulatory penalties, and loss of trust. | Medium | Apply role/business-need access, masking, logging, retention governance, and privacy review. |
| Claims are assigned to unauthorized personnel or statutory deadlines are missed. | Compliance / Operational | Delayed handling, improper decisions, penalties, and claimant harm. | Medium | Configure jurisdiction and licensing controls, workload monitoring, alerts, and escalation. |
| Rating rules or factors are outdated. | Financial / Business | Incorrect premiums, disputes, and reporting errors. | Medium | Version rating inputs, record approvals/effective dates, and require governed updates. |
| Business operating procedures are not defined consistently. | Operational | Users bypass workflows or apply inconsistent decisions. | Medium | Approve lifecycle states, authority matrix, exception paths, and operating procedures before validation. |

## 17. Open Questions

| ID | Question | Decision owner | Blocks |
|---|---|---|---|
| OQ-01 | Which country, states, provinces, or other jurisdictions are in the initial release? | Business owner / compliance | BR-1.1.1, BR-1.1.2, BR-2.1.1, NFR-COMP-01 |
| OQ-02 | What employer identity validation, duplicate rules, and required-field catalog apply? | Policy operations | BR-1.1.1, BR-1.1.3, NFR-DATA-01 |
| OQ-03 | What jurisdiction-specific policy language, endorsements, effective-date, cancellation, and backdating rules apply? | Legal / compliance | BR-2.1.1–BR-2.1.3, NFR-COMP-01 |
| OQ-04 | Which policy statuses and approval authorities are required? | Business owner / policy operations | BR-2.1.1, policy state model |
| OQ-05 | What rating plans, rates, factors, calculation tolerances, and performance targets apply? | Underwriting / premium operations | BR-3.1.1–BR-3.1.4, NFR-PERF-01, NFR-DATA-01 |
| OQ-06 | What statutory claim acknowledgment, assignment, investigation, decision, and reporting deadlines apply? | Compliance / claims leadership | BR-4.1.4, BR-4.2.1–BR-4.2.4, NFR-COMP-01 |
| OQ-07 | What benefit eligibility, waiting periods, maximums, durations, payment schedules, and dispute rules apply by jurisdiction? | Legal / benefits leadership | BR-5.1.1–BR-5.1.4 |
| OQ-08 | What payment approval limits, segregation of duties, payment methods, reconciliation tolerances, and retry rules apply? | Finance / benefits operations | BR-5.1.3–BR-5.1.4 |
| OQ-09 | Which regulatory bodies, reports, schemas, submission channels, frequencies, and deadlines are required? | Compliance | BR-6.1.1, BR-6.1.3, NFR-COMP-01 |
| OQ-10 | What record-retention periods and legal holds apply to policies, claims, medical information, payments, and audit events? | Legal / compliance / privacy | BR-6.1.2–BR-6.1.3, BU-6.2, NFR-SEC-02, NFR-AUD-01 |
| OQ-11 | Which privacy laws, data residency rules, consent/notice obligations, and disclosure restrictions apply? | Privacy / legal | BR-6.1.2–BR-6.1.3, NFR-SEC-01, NFR-COMP-01 |
| OQ-12 | What named payroll, billing/finance, CRM, regulatory, notification, and document systems must integrate, and what are their interface contracts? | Enterprise architecture / system owners | Integration and interface requirements |
| OQ-13 | What authentication, authorization, segregation-of-duties, and privileged-access controls are required? | Security | NFR-SEC-01, security role matrix |
| OQ-14 | How often must access reviews occur, and what evidence is required? | Security / privacy | NFR-SEC-01 |
| OQ-15 | What audit immutability, export, legal-hold, and deletion controls are required? | Compliance / security | NFR-SEC-02, NFR-AUD-01 |
| OQ-16 | What data masking, redaction, and support access rules apply to claimant medical and personal information? | Privacy / security | Security role matrix, NFR-UX-01 |
| OQ-17 | What KPI definitions, dashboard users, refresh times, filters, and export formats are required? | Business owner / operations | Reporting and Analytics |
| OQ-18 | What response-time, throughput, concurrency, and batch-volume targets apply to core workflows? | Business owner / operations | NFR-PERF-01 |
| OQ-19 | What service hours, availability target, maintenance window, incident priority, recovery time, and recovery point targets apply? | Operations / business owner | NFR-AVAIL-01 |
| OQ-20 | What accessibility standard, supported browsers/devices, languages, time zones, and notification channels are required? | Business owner / UX / compliance | NFR-UX-01 |

## 18. Requirements Traceability

| Objective | BR ID | Source |
|---|---|---|
| OBJ-01 | BR-1.1.1 | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| OBJ-01 | BR-1.1.2 | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| OBJ-01 | BR-1.1.3 | User request; KB search result on record retention and audit trail |
| OBJ-01 | BR-2.1.1 | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| OBJ-01 | BR-2.1.2 | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| OBJ-01 | BR-2.1.3 | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf; KB search result on audit trail |
| OBJ-02 | BR-3.1.1 | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| OBJ-02 | BR-3.1.2 | User request; KB search result on audit trail |
| OBJ-02 | BR-3.1.3 | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| OBJ-02 | BR-3.1.4 | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| OBJ-03 | BR-4.1.1 | User request; KB: [6] Chapter 6_Claims.pdf |
| OBJ-03 | BR-4.1.2 | User request; KB: [6] Chapter 6_Claims.pdf |
| OBJ-03 | BR-4.1.3 | KB: [6] Chapter 6_Claims.pdf |
| OBJ-03 | BR-4.1.4 | KB search result on jurisdiction-specific compliance |
| OBJ-03 | BR-4.2.1 | KB: [6] Chapter 6_Claims.pdf; KB search result on record retention and audit trail |
| OBJ-03 | BR-4.2.2 | KB search result on jurisdiction-specific compliance |
| OBJ-03 | BR-4.2.3 | KB: [6] Chapter 6_Claims.pdf; KB: [7] Chapter 9_Insurance Policies.pdf |
| OBJ-03 | BR-4.2.4 | KB search result on record retention and audit trail |
| OBJ-04 | BR-5.1.1 | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| OBJ-04 | BR-5.1.2 | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| OBJ-04 | BR-5.1.3 | User request; KB search result on record retention and audit trail |
| OBJ-04 | BR-5.1.4 | User request; jurisdictional thresholds not provided |
| OBJ-05 | BR-6.1.1 | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| OBJ-05 | BR-6.1.2 | KB search result on record retention and audit trail |
| OBJ-05 | BR-6.1.3 | KB search result on record retention and privacy |
| OBJ-05 | BR-6.1.4 | User request; KB: [6] Chapter 6_Claims.pdf |
| OBJ-06 | BR-1.1.1 | User request; KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| OBJ-06 | BR-4.1.4 | KB search result on jurisdiction-specific compliance |
| OBJ-06 | BR-6.1.2 | KB search result on record retention and audit trail |
| OBJ-06 | BR-6.1.3 | KB search result on record retention and privacy |

## 19. References

1. User request: “Execute a complete end-to-end, single-pass SDLC for a Workers' Compensation Insurance Management web application.”
2. KB document: `[5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf`.
3. KB document: `[6] Chapter 6_Claims.pdf`.
4. KB document: `[7] Chapter 9_Insurance Policies.pdf`.
5. KB search result: Workers' Compensation Insurance Management Web Application business requirements synthesis.
6. KB search result: Regulatory Compliance and Jurisdiction-Specific Reporting.
7. KB search result: record retention, privacy, and audit trail guidance.

No intake documents or upstream workflow artifacts were available.

## 20. Glossary

| Term | Definition | Source |
|---|---|---|
| Employer | Business entity obtaining or maintaining workers' compensation coverage. | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Workers' compensation | Insurance coverage and statutory benefits associated with employee work-related injury or illness. | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| FNOL | First Notice of Loss; the initial report of a workplace injury, illness, or related claim event. | KB: [6] Chapter 6_Claims.pdf |
| Policy declaration / information page | Record identifying the insured, coverage period, and applicable states or jurisdictions. | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Experience modification | Rating factor that adjusts premium based on applicable prior loss experience or approved rating rules. | KB: [5] Chapter 9_Workers Compensation and Employers Liability Insurance.pdf |
| Reserve | Financial amount established or adjusted to reflect expected claim obligations. | KB search result on jurisdiction-specific compliance |
| Adjudication | Documented determination of claim coverage, liability, and payable outcome. | KB: [6] Chapter 6_Claims.pdf |
| Jurisdiction | State, province, country, or other legal area whose workers' compensation rules apply. | KB search result on jurisdiction-specific compliance |

## 21. Quality Gate Summary

- Six capabilities have requirements, rules, data, exceptions, capability NFR pointers, dependencies, and sources.
- Each BR requirement includes what must happen, business rationale, priority, and source.
- Business rules use condition/outcome form and identify sources.
- Objectives map to BR IDs in the traceability table.
- Missing statutory, operational, integration, performance, accessibility, and retention details are recorded as Open Questions rather than invented.
- No user stories, acceptance criteria, backlog items, implementation tasks, or technical architecture are included.
