package com.fair311.model;

import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** Per-NTA entry of a {@link DispatchRequest}. Ages are in hours at the cycle boundary. */
public record NtaSnapshot(
        String ntaCode,
        Integer incomeQuartile,
        Double renterHouseholds,
        int openIncidents,
        int openReports,
        double oldestOpenAgeH,
        List<Double> openIncidentAgesH,
        // SNAKE_CASE would render these as "arrivals24h"/"arrivals7d"; the schema says otherwise
        @JsonProperty("arrivals_24h") int arrivals24h,
        @JsonProperty("arrivals_7d") int arrivals7d) {}
