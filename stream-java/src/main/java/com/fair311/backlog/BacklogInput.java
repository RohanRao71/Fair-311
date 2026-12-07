package com.fair311.backlog;

import com.fair311.model.Assignment;
import com.fair311.model.ComplaintEvent;
import com.fair311.model.NtaEquity;

/** Union of the three inputs merged into the backlog processor (never serialised). */
public sealed interface BacklogInput {
    record Report(ComplaintEvent event, NtaEquity equity) implements BacklogInput {}

    record Control(ComplaintEvent event) implements BacklogInput {}

    record Assigned(Assignment assignment) implements BacklogInput {}

    static BacklogInput report(ComplaintEvent e, NtaEquity eq) {
        return new Report(e, eq);
    }

    static BacklogInput control(ComplaintEvent e) {
        return new Control(e);
    }

    static BacklogInput assigned(Assignment a) {
        return new Assigned(a);
    }
}
