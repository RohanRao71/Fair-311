package com.fair311;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Tiny {@code --key value} / {@code --flag} parser; non-option tokens are positional. */
public final class CliArgs {
    private final Map<String, String> options = new HashMap<>();
    private final List<String> positional = new ArrayList<>();

    public CliArgs(String[] args) {
        for (int i = 0; i < args.length; i++) {
            String a = args[i];
            if (a.startsWith("--")) {
                String key = a.substring(2);
                boolean hasValue = i + 1 < args.length && !args[i + 1].startsWith("--");
                options.put(key, hasValue ? args[++i] : "true");
            } else {
                positional.add(a);
            }
        }
    }

    public String get(String key, String def) {
        return options.getOrDefault(key, def);
    }

    public long getLong(String key, long def) {
        return options.containsKey(key) ? Long.parseLong(options.get(key)) : def;
    }

    public double getDouble(String key, double def) {
        return options.containsKey(key) ? Double.parseDouble(options.get(key)) : def;
    }

    public boolean flag(String key) {
        return Boolean.parseBoolean(options.getOrDefault(key, "false"));
    }

    public String positional(int i) {
        if (i >= positional.size()) {
            throw new IllegalArgumentException("missing positional argument #" + (i + 1));
        }
        return positional.get(i);
    }
}
