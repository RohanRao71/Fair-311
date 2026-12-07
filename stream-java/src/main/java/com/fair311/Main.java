package com.fair311;

import com.fair311.backlog.BacklogApp;
import com.fair311.replay.ComplaintReplayer;
import com.fair311.replay.EquitySeeder;
import java.util.Arrays;

/** Entry point dispatching to the streaming-layer sub-commands. */
public final class Main {
    private Main() {}

    public static void main(String[] args) throws Exception {
        if (args.length == 0) {
            System.err.println("usage: <seed|replay|backlog> [options]  (see README)");
            System.exit(2);
        }
        String[] rest = Arrays.copyOfRange(args, 1, args.length);
        switch (args[0]) {
            case "seed" -> EquitySeeder.run(rest);
            case "replay" -> ComplaintReplayer.run(rest);
            case "backlog" -> BacklogApp.run(rest);
            default -> {
                System.err.println("unknown command: " + args[0]);
                System.exit(2);
            }
        }
    }
}
