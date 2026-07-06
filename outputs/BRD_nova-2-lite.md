## Business Requirements Document: Loan Eligibility Process

### 1. Executive Summary

This process determines whether a customer’s loan application should be approved, referred for manual review, or rejected. It evaluates the applicant’s eligibility based on age, credit history, loan amount requested, financial stability, and employment history. When approved, the process also calculates the interest rate offered.

### 2. Business Rules

| Rule ID | Description | Values/Thresholds | Outcome |
| --- | --- | --- | --- |
| R01 | Minimum age requirement | Applicant age ≥ 21 years | Reject if under 21 |
| R02 | Minimum credit score | Credit score ≥ 620 | Reject if below 620 |
| R03 | Maximum loan amount | Requested amount ≤ $500,000 | Reject if above $500,000 |
| R04 | Active bankruptcy | No active bankruptcy on file | Reject if active bankruptcy exists |
| R05 | Debt-to-income (DTI) ratio | DTI ≤ 0.43 | Reject if DTI > 0.43 |
| R06 | Employment stability | Employment duration ≥ 24 months | Manual review if < 24 months |
| R07 | High loan amount with weak credit | Requested amount > $250,000 AND Credit score < 740 | Manual review if both conditions met |
| I01 | Base interest rate | Starting rate: 7.50% | Applied to all applicants |
| I02 | Strong credit discount | Credit score ≥ 740 | Subtract 1.25 percentage points |
| I03 | Existing customer discount | Existing customer status | Subtract 0.50 percentage points |
| I04 | Low DTI discount | DTI ≤ 0.30 | Subtract 0.25 percentage points |
| I05 | Manual review rate adjustment | When referred for review | Add 0.75 percentage points to base rate |

### 3. Decision Flow

The evaluation follows this sequence:

1. **Hard Rejections** — Apply rules R01 through R05 in order. If any condition is met, the application is immediately rejected with a specific reason.
2. **Calculate DTI** — Determine the applicant’s debt-to-income ratio by dividing monthly debt by monthly income.
3. **Calculate Employment Duration** — Measure the number of months the applicant has been employed.
4. **Determine Interest Rate** — Start with a base rate of 7.50%. Apply discounts I02, I03, and I04 in that order if the applicant qualifies.
5. **Manual Review Checks** — 
    - If employment duration is less than 24 months (R06), refer for manual review and increase the rate by 0.75%.
    - If the requested amount exceeds $250,000 and the credit score is below 740 (R07), refer for manual review with the calculated rate.
6. **Approval** — If the application passes all checks, approve it with the calculated interest rate.

### 4. Actors & Inputs

**Actors:**

- **Loan Officer** — Submits the application and receives the decision.
- **Underwriter** — Reviews applications flagged for manual review.
- **System** — Performs automated evaluations and calculations.

**Inputs Required:**

- Applicant age
- Credit score
- Requested loan amount
- Monthly income
- Monthly debt
- Employment start date
- Existing customer status
- Active bankruptcy status

### 5. Assumptions & Gaps

**Assumptions:**

- The current date is used to calculate employment duration.
- All monetary values are expressed in US dollars.
- The system can accurately retrieve the current date.

**Gaps Requiring Stakeholder Verification:**

- **Credit Score Bands:** Are there additional tiers or thresholds for credit scores that should influence the decision or interest rate?
- **DTI Calculation Method:** Is the division method (rounding half up) the preferred approach for all cases?
- **Employment Duration Cap:** The code caps employment duration at `Integer.MAX_VALUE` (2,147,483,647 months) if the calculation exceeds this limit. Is this an acceptable approach, or should there be a more practical upper limit?
- **Interest Rate Adjustments:** Are the specific percentage point adjustments for discounts and manual review the final values, or should they be subject to periodic review?
- **Manual Review Criteria:** Are there additional criteria that should trigger a manual review, or are the current ones sufficient?
- **Base Interest Rate:** Is the base rate of 7.50% fixed, or does it vary based on market conditions?
- **Loan Amount Thresholds:** Is $250,000 the correct threshold for triggering a manual review when combined with a credit score below the preferred tier?
- **Active Bankruptcy Definition:** How is “active bankruptcy” defined and determined? Is it solely based on a boolean flag, or are there other factors to consider?

These clarifications will ensure the process aligns with business goals and regulatory requirements.