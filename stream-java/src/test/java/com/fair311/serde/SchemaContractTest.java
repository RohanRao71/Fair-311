package com.fair311.serde;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;

import com.fair311.model.Assignment;
import com.fair311.model.BacklogLogEntry;
import com.fair311.model.ComplaintEvent;
import com.fair311.model.DispatchRequest;
import com.fair311.model.NtaEquity;
import com.fair311.model.NtaSnapshot;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

/**
 * JSON contract tests for every topic against the shared schemas in {@code schemas/}: what Java
 * writes must validate, and what Python writes (fixtures identical to tests/test_contracts.py)
 * must validate and deserialise.
 */
class SchemaContractTest {
    static final String PY_COMPLAINT = """
            {"event_type": "REPORT", "ts_ms": 1727743495000, "unique_key": "62626908",
             "nta_code": "MN1002", "incident_key": "1019400003"}""";
    static final String PY_EQUITY = """
            {"nta_code": "BK5591", "nta_name": "Park", "borough": "Brooklyn", "households": 0,
             "renter_households": 0, "median_income": null, "income_quartile": null}""";
    static final String PY_ASSIGNMENT = """
            {"run_id": "r1", "cycle_id": 118000, "cycle_ts_ms": 1704067200000, "policy": "fair_lp",
             "demand_source": "corrected", "epsilon": 0.1, "capacity": 10, "solver_status": "optimal",
             "objective": 3.25, "allocations": [{"nta_code": "BX0101", "reactive": 2, "proactive": 2}]}""";

    static String json(Object o) throws Exception {
        return Json.MAPPER.writeValueAsString(o);
    }

    @Test
    void javaWrittenMessagesValidate() throws Exception {
        NtaSnapshot s = new NtaSnapshot("BX0101", 1, 1000.0, 2, 3, 3.0, List.of(3.0, 1.0), 3, 3);
        DispatchRequest req = new DispatchRequest("r1", 7, 100, List.of(s));
        assertEquals(Set.of(), Schemas.errors("dispatch-request", json(req)));
        assertEquals(Set.of(), Schemas.errors("backlog-log", json(BacklogLogEntry.snapshot(req))));
        assertEquals(Set.of(), Schemas.errors("backlog-log",
                json(BacklogLogEntry.resolution("r1", 7, 100, "BX0101", "A", List.of(1L, 2L)))));
        assertEquals(Set.of(), Schemas.errors("complaint-event", json(ComplaintEvent.tick(100))));
        assertEquals(Set.of(), Schemas.errors("complaint-event", json(ComplaintEvent.end(100))));
        assertEquals(Set.of(), Schemas.errors("nta-equity",
                json(new NtaEquity("BX0101", "Mott Haven", "Bronx", 1200, 1000, 30000.0, 1))));
        assertEquals(Set.of(), Schemas.errors("assignment", json(new Assignment("r1", 7, 100, "fcfs", "raw", null, 10,
                "fcfs", null, List.of(new Assignment.Allocation("BX0101", 1, 0))))));
    }

    @Test
    void pythonWrittenMessagesValidateAndParse() throws Exception {
        assertEquals(Set.of(), Schemas.errors("complaint-event", PY_COMPLAINT));
        assertEquals(Set.of(), Schemas.errors("nta-equity", PY_EQUITY));
        assertEquals(Set.of(), Schemas.errors("assignment", PY_ASSIGNMENT));
        Json.MAPPER.readValue(PY_COMPLAINT, ComplaintEvent.class);
        Json.MAPPER.readValue(PY_EQUITY, NtaEquity.class);
        Json.MAPPER.readValue(PY_ASSIGNMENT, Assignment.class);
    }

    @Test
    void schemasRejectContractViolations() {
        assertFalse(Schemas.errors("complaint-event", """
                {"event_type": "REPORT", "ts_ms": 1}""").isEmpty()); // REPORT without nta/incident
        assertFalse(Schemas.errors("assignment", PY_ASSIGNMENT.replace("\"reactive\": 2", "\"reactive\": -1"))
                .isEmpty());
        assertFalse(Schemas.errors("assignment", PY_ASSIGNMENT.replace("fair_lp", "random")).isEmpty());
        assertFalse(Schemas.errors("nta-equity", PY_EQUITY.replace("\"income_quartile\": null",
                "\"income_quartile\": 5")).isEmpty());
        assertFalse(Schemas.errors("backlog-log", """
                {"type": "RESOLUTION", "run_id": "r", "cycle_id": 1, "ts_ms": 1}""").isEmpty());
    }

    @Test
    void backlogLogEmbedsTheDispatchRequestSchema() {
        ObjectNode dr = (ObjectNode) Schemas.load("dispatch-request").deepCopy();
        dr.remove(List.of("$schema", "$id"));
        JsonNode embedded = Schemas.load("backlog-log").get("$defs").get("DispatchRequest");
        assertEquals(dr, embedded);
    }
}
