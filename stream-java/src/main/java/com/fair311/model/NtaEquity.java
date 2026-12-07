package com.fair311.model;

/** Value of the compacted {@code nta-equity} topic. */
public record NtaEquity(
        String ntaCode,
        String ntaName,
        String borough,
        double households,
        double renterHouseholds,
        Double medianIncome,
        Integer incomeQuartile) {}
