package com.example.lending;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.Period;

/**
 * Service that decides whether a loan application is approved,
 * referred for manual review, or rejected.
 */
public class LoanEligibilityService {

    private static final BigDecimal MAX_DTI_RATIO = new BigDecimal("0.43");
    private static final int MIN_CREDIT_SCORE = 620;
    private static final int PREFERRED_CREDIT_SCORE = 740;
    private static final BigDecimal MAX_LOAN_AMOUNT = new BigDecimal("500000");
    private static final int MIN_EMPLOYMENT_MONTHS = 24;

    public LoanDecision evaluate(LoanApplication app) {
        // Hard rejections first
        if (app.getApplicantAge() < 21) {
            return LoanDecision.reject("Applicant must be at least 21 years old");
        }
        if (app.getCreditScore() < MIN_CREDIT_SCORE) {
            return LoanDecision.reject("Credit score below minimum threshold of " + MIN_CREDIT_SCORE);
        }
        if (app.getRequestedAmount().compareTo(MAX_LOAN_AMOUNT) > 0) {
            return LoanDecision.reject("Requested amount exceeds maximum of " + MAX_LOAN_AMOUNT);
        }
        if (app.hasActiveBankruptcy()) {
            return LoanDecision.reject("Active bankruptcy on file");
        }

        // Debt-to-income check
        BigDecimal dti = app.getMonthlyDebt()
                .divide(app.getMonthlyIncome(), 4, BigDecimal.ROUND_HALF_UP);
        if (dti.compareTo(MAX_DTI_RATIO) > 0) {
            return LoanDecision.reject("Debt-to-income ratio " + dti + " exceeds " + MAX_DTI_RATIO);
        }

        // Employment stability
        int employmentMonths = Period.between(
                app.getEmploymentStartDate(), LocalDate.now()).toTotalMonths() > Integer.MAX_VALUE
                ? Integer.MAX_VALUE
                : (int) Period.between(app.getEmploymentStartDate(), LocalDate.now()).toTotalMonths();

        boolean stableEmployment = employmentMonths >= MIN_EMPLOYMENT_MONTHS;
        boolean strongCredit = app.getCreditScore() >= PREFERRED_CREDIT_SCORE;

        // Interest rate tiering
        BigDecimal baseRate = new BigDecimal("7.50");
        if (strongCredit) {
            baseRate = baseRate.subtract(new BigDecimal("1.25"));
        }
        if (app.isExistingCustomer()) {
            baseRate = baseRate.subtract(new BigDecimal("0.50"));
        }
        if (dti.compareTo(new BigDecimal("0.30")) <= 0) {
            baseRate = baseRate.subtract(new BigDecimal("0.25"));
        }

        // Decision routing
        if (!stableEmployment) {
            return LoanDecision.manualReview(
                "Employment history under " + MIN_EMPLOYMENT_MONTHS + " months - requires underwriter review",
                baseRate.add(new BigDecimal("0.75")));
        }

        if (app.getRequestedAmount().compareTo(new BigDecimal("250000")) > 0 && !strongCredit) {
            return LoanDecision.manualReview(
                "High loan amount with credit score below preferred tier", baseRate);
        }

        return LoanDecision.approve(baseRate);
    }
}
