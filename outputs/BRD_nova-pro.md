# Business Requirements Document (BRD) for Loan Eligibility Process

## Executive Summary

This document outlines the business capability for determining the eligibility of a loan application. The process evaluates various applicant attributes and financial metrics to decide whether a loan should be approved, referred for manual review, or rejected outright. The goal is to streamline the loan approval process while maintaining risk management standards.

## Business Rules

| Rule ID | Description | Values/Thresholds | Outcome |
| --- | --- | --- | --- |
| AGE-001 | Applicant age check | Applicant must be at least 21 years old | Reject if under 21 |
| CREDIT-001 | Minimum credit score | Minimum credit score of 620 | Reject if below 620 |
| AMOUNT-001 | Maximum loan amount | Maximum loan amount of $500,000 | Reject if above $500,000 |
| BANKRUPTCY-001 | Active bankruptcy check | Presence of active bankruptcy | Reject if active bankruptcy is found |
| DTI-001 | Debt-to-income ratio check | Maximum debt-to-income ratio of 0.43 | Reject if ratio exceeds 0.43 |
| EMPLOYMENT-001 | Minimum employment duration | Minimum employment duration of 24 months | Manual review if under 24 months |
| CREDIT-002 | Preferred credit score for lower rates | Preferred credit score of 740 | Lower interest rate if 740 or above |
| CUSTOMER-001 | Existing customer discount | Existing customers get a rate reduction | Lower interest rate for existing customers |
| DTI-002 | Additional rate reduction for low DTI | Debt-to-income ratio of 0.30 or below | Additional lower interest rate if DTI is 0.30 or below |
| AMOUNT-002 | Manual review for high loan amounts | Loan amounts above $250,000 | Manual review if amount is above $250,000 and credit score is below preferred tier |

## Decision Flow

1. **Hard Rejections**: The process first checks for conditions that would result in an immediate rejection:
   - Applicant age must be at least 21 years old.
   - Credit score must be at least 620.
   - Requested loan amount must not exceed $500,000.
   - There must be no active bankruptcy on file.
   - Debt-to-income (DTI) ratio must not exceed 0.43.
   
2. **Manual Review Conditions**: If the applicant does not meet the hard rejection criteria, the process then checks for conditions that would require manual review by an underwriter:
   - Employment duration must be at least 24 months.
   - For loan amounts above $250,000, the credit score must be at or above the preferred tier (740).

3. **Approval**: If none of the above conditions are met, the loan application is approved. Interest rates are tiered based on credit score, existing customer status, and DTI ratio.

## Actors & Inputs

- **Applicant**: Provides personal information including age, credit score, employment history, and financial details like monthly income and debt.
- **Loan Application System**: Supplies the requested loan amount and existing customer status.

## Assumptions & Gaps

- **Income Verification**: The process assumes that the provided monthly income and debt figures are accurate and verified. Any discrepancies could lead to incorrect decisions.
- **Employment Start Date**: The process relies on the accuracy of the employment start date to calculate employment duration. Any errors in this data could misclassify the applicant's employment stability.
- **Interest Rate Adjustments**: The process applies interest rate adjustments based on credit score, existing customer status, and DTI ratio. However, external market conditions or policy changes could affect these rates, which are not accounted for in the current process.
- **Manual Review Criteria**: The conditions for manual review are clearly defined, but the specific actions taken during the review are not detailed in this document. Stakeholders should verify the procedures followed during manual reviews.