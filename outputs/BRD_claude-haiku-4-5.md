# Business Requirements Document
## Loan Eligibility & Pricing Engine

---

## 1. Executive Summary

This system automates the initial screening and approval decision for consumer loan applications. It evaluates applicants against a series of financial and personal criteria to determine whether a loan should be:

- **Approved** immediately with an automatically calculated interest rate
- **Referred for Manual Review** by an underwriter with a recommended rate
- **Rejected** outright due to disqualifying factors

The system applies hard eligibility rules first (age, credit score, bankruptcy status), then evaluates financial capacity (debt-to-income ratio), employment stability, and loan size. Approved applicants receive interest rates that vary based on creditworthiness, customer history, and financial leverage. This automation reduces processing time for straightforward applications while flagging complex cases for human judgment.

---

## 2. Business Rules

| Rule ID | Description | Values/Thresholds | Outcome |
|---------|-------------|-------------------|---------|
| **R-001** | Minimum age requirement | Applicant must be ≥ 21 years old | **REJECT** if under 21 |
| **R-002** | Minimum credit score | Credit score ≥ 620 | **REJECT** if below 620 |
| **R-003** | Maximum loan amount | Requested amount ≤ $500,000 | **REJECT** if exceeded |
| **R-004** | Bankruptcy disqualification | No active bankruptcy on file | **REJECT** if active bankruptcy exists |
| **R-005** | Debt-to-income ratio limit | Monthly debt ÷ monthly income ≤ 0.43 (43%) | **REJECT** if ratio exceeds 43% |
| **R-006** | Employment stability threshold | Current employment ≥ 24 months | **MANUAL REVIEW** if under 24 months |
| **R-007** | Preferred credit tier | Credit score ≥ 740 | Qualifies for rate discount (see R-010) |
| **R-008** | High loan + weak credit flag | Loan amount > $250,000 AND credit score < 740 | **MANUAL REVIEW** |
| **R-009** | Base interest rate | Starting rate for all approved loans | 7.50% |
| **R-010** | Strong credit discount | Credit score ≥ 740 | Rate reduction: **−1.25%** |
| **R-011** | Existing customer discount | Applicant is existing customer | Rate reduction: **−0.50%** |
| **R-012** | Low debt-to-income discount | Debt-to-income ratio ≤ 0.30 (30%) | Rate reduction: **−0.25%** |
| **R-013** | Unstable employment rate penalty | Employment < 24 months (manual review cases) | Rate increase: **+0.75%** |

---

## 3. Decision Flow

The system evaluates applications in the following sequence:

```
START
  ↓
[R-001] Age ≥ 21?  ──NO──→ REJECT
  ↓ YES
[R-002] Credit Score ≥ 620?  ──NO──→ REJECT
  ↓ YES
[R-003] Loan Amount ≤ $500K?  ──NO──→ REJECT
  ↓ YES
[R-004] No Active Bankruptcy?  ──NO──→ REJECT
  ↓ YES
[R-005] DTI Ratio ≤ 43%?  ──NO──→ REJECT
  ↓ YES
[Calculate Base Interest Rate]
  ├─ Start: 7.50%
  ├─ Apply R-010 (Strong Credit: −1.25% if score ≥ 740)
  ├─ Apply R-011 (Existing Customer: −0.50%)
  └─ Apply R-012 (Low DTI: −0.25% if DTI ≤ 30%)
  ↓
[R-006] Employment ≥ 24 months?  ──NO──→ MANUAL REVIEW + 0.75% penalty
  ↓ YES
[R-008] Loan > $250K AND Credit < 740?  ──YES──→ MANUAL REVIEW
  ↓ NO
APPROVE with calculated rate
  ↓
END
```

**Key Sequencing Notes:**
- Hard rejections (age, credit, amount, bankruptcy, DTI) are evaluated first and stop processing immediately
- Interest rate is calculated before employment/high-loan checks
- Manual review cases receive a rate recommendation based on calculated tier
- Only applications passing all hard rules proceed to employment and loan-size checks

---

## 4. Actors & Inputs

### Primary Actors
- **Loan Applicant** — provides personal and financial information
- **Automated System** — executes eligibility rules and generates decision
- **Underwriter** — reviews flagged applications requiring manual judgment
- **Loan Officer** — communicates decision and terms to applicant

### Required Input Data

| Data Element | Source | Used In Rules |
|--------------|--------|---------------|
| Applicant Age | Application form | R-001 |
| Credit Score | Credit bureau report | R-002, R-007 |
| Requested Loan Amount | Application form | R-003, R-008 |
| Bankruptcy Status | Credit report / court records | R-004 |
| Monthly Debt Obligations | Credit report / application | R-005, R-012 |
| Monthly Income | Pay stubs / tax returns / employer verification | R-005, R-012 |
| Employment Start Date | Application form / employer verification | R-006 |
| Current Date | System clock | R-006 (to calculate tenure) |
| Existing Customer Status | Customer database | R-011 |

---

## 5. Assumptions & Gaps

### Explicit Assumptions in Current Design

1. **Monthly Debt Definition** — "Monthly debt" is assumed to include all recurring obligations (credit cards, auto loans, mortgages, student loans, etc.). *Verify: Does this include child support, alimony, or court-ordered payments?*

2. **Monthly Income Definition** — "Monthly income" is assumed to be gross income before taxes. *Verify: Should this be net income? Should it include bonuses, commissions, or investment income?*

3. **Employment Tenure Calculation** — Tenure is measured from employment start date to today. *Verify: Should gaps in employment be considered, or only current continuous tenure?*

4. **Existing Customer Definition** — An applicant is flagged as "existing customer" if they have a prior relationship with the lender. *Verify: What constitutes an existing customer? (e.g., prior loan, deposit account, minimum account age?)*

5. **Current Date** — System uses today's date to calculate employment tenure. *Verify: Should this be the application submission date instead?*

6. **Bankruptcy Status** — Only "active" bankruptcies trigger rejection. *Verify: What is the definition of "active"? (e.g., Chapter 7 vs. Chapter 13, discharged vs. ongoing?)*

### Identified Gaps & Ambiguities

| Gap | Business Impact | Recommendation |
|-----|-----------------|-----------------|
| **No maximum age limit** | Elderly applicants may be approved without additional scrutiny | Clarify if age > 65 or 70 requires special handling |
| **No income verification threshold** | System does not validate income documentation | Define required documentation by income level or loan amount |
| **No collateral/security consideration** | All loans treated as unsecured | Clarify if secured loans follow different rules |
| **No co-applicant/co-signer logic** | Only primary applicant evaluated | Specify if co-applicant income/credit can offset primary applicant weaknesses |
| **No loan purpose consideration** | Same rules apply to auto, home, personal, business loans | Confirm if loan type affects eligibility or pricing |
| **No geographic/state-specific rules** | Usury laws and regulations vary by state | Verify compliance with applicable state lending laws |
| **No rate floor or ceiling** | Interest rate could theoretically go negative or very high | Define minimum and maximum allowable rates |
| **No appeal/reconsideration process** | Rejected applicants have no defined path to reapply | Specify waiting period or conditions for reapplication |
| **No fraud/identity verification** | System does not validate applicant identity | Clarify if KYC/AML checks are performed separately |
| **No loan term/amortization period** | Rate is calculated but loan structure is undefined | Specify standard loan terms (e.g., 36, 60, 84 months) |
| **Manual review criteria lack detail** | Underwriters receive minimal guidance on unstable employment or high-loan cases | Provide underwriting guidelines for manual review cases |
| **No adverse action notice template** | Rejected applicants need formal notification | Ensure compliance with Fair Credit Reporting Act (FCRA) requirements |

### Recommended Clarifications for Stakeholders

1. **Debt-to-Income Calculation Precision** — Confirm rounding method and whether the 43% threshold is a hard stop or a guideline.
2. **Rate Discount Stacking** — Confirm that all applicable discounts stack (e.g., strong credit + existing customer + low DTI all apply simultaneously).
3. **Manual Review SLA** — Define expected turnaround time for underwriter review and decision communication.
4. **Rate Lock Period** — Specify how long the calculated rate is valid before the applicant must accept or reapply.
5. **Regulatory Compliance** — Confirm this system complies with Fair Lending Act, Equal Credit Opportunity Act (ECOA), and state-specific lending regulations.

---

**Document Version:** 1.0  
**Last Updated:** [Current Date]  
**Prepared For:** Business Stakeholders, Compliance, Underwriting Team