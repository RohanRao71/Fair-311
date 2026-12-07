package com.fair311.serde;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.fair311.model.Assignment;
import com.fair311.model.BacklogLogEntry;
import com.fair311.model.ComplaintEvent;
import com.fair311.model.DispatchRequest;
import com.fair311.model.NtaEquity;
import com.fair311.model.NtaSnapshot;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.List;
import org.junit.jupiter.api.Test;

/** Messages exactly as the Python side writes/reads them (docs/schemas.md). */
class JsonContractTest {

    @Test
    void parsesPythonExportedComplaint() throws Exception {
        ComplaintEvent e = Json.MAPPER.readValue("""
                {"event_type": "REPORT", "ts_ms": 1727743495000, "unique_key": "62626908",
                 "nta_code": "MN1002", "incident_key": "1019400003"}""", ComplaintEvent.class);
        assertTrue(e.isReport());
        assertEquals(1_727_743_495_000L, e.tsMs());
        assertEquals("1019400003", e.incidentKey());
        assertNull(e.latitude());
    }

    @Test
    void parsesPythonExportedEquityWithNullQuartile() throws Exception {
        NtaEquity eq = Json.MAPPER.readValue("""
                {"nta_code": "BK0101", "nta_name": "Greenpoint", "borough": "Brooklyn", "households": 19771,
                 "renter_households": 16214, "median_income": 129172.29, "income_quartile": 4}""", NtaEquity.class);
        assertEquals(4, eq.incomeQuartile());
        NtaEquity park = Json.MAPPER.readValue("""
                {"nta_code": "BK5591", "nta_name": "Park", "borough": "Brooklyn", "households": 0,
                 "renter_households": 0, "median_income": null, "income_quartile": null}""", NtaEquity.class);
        assertNull(park.incomeQuartile());
    }

    @Test
    void parsesPythonAssignment() throws Exception {
        Assignment a = Json.MAPPER.readValue("""
                {"run_id": "r1", "cycle_id": 118000, "cycle_ts_ms": 1704067200000, "policy": "fair_lp",
                 "demand_source": "corrected", "epsilon": 0.1, "capacity": 10, "solver_status": "optimal",
                 "objective": 3.25, "allocations": [{"nta_code": "BX0101", "reactive": 2, "proactive": 2}]}""",
                Assignment.class);
        assertEquals(new Assignment.Allocation("BX0101", 2, 2), a.allocations().getFirst());
        assertEquals(0.1, a.epsilon());
    }

    @Test
    void writesSnakeCaseDispatchRequestAndOmitsNullLogFields() throws Exception {
        NtaSnapshot s = new NtaSnapshot("BX0101", 1, 1000.0, 2, 3, 3.0, List.of(3.0, 1.0), 3, 3);
        DispatchRequest req = new DispatchRequest("r1", 7, 100, List.of(s));
        JsonNode n = Json.MAPPER.readTree(Json.MAPPER.writeValueAsBytes(req));
        assertEquals("r1", n.get("run_id").asText());
        JsonNode nta = n.get("ntas").get(0);
        for (String f : List.of("nta_code", "income_quartile", "renter_households", "open_incidents", "open_reports",
                "oldest_open_age_h", "open_incident_ages_h", "arrivals_24h", "arrivals_7d")) {
            assertTrue(nta.has(f), "missing " + f);
        }
        JsonNode log = Json.MAPPER.readTree(Json.MAPPER.writeValueAsBytes(BacklogLogEntry.snapshot(req)));
        assertEquals("SNAPSHOT", log.get("type").asText());
        assertTrue(!log.has("incident_key") && log.has("snapshot"));
    }
}
