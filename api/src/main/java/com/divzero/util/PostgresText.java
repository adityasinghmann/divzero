package com.divzero.util;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * PostgreSQL cannot store U+0000 (NUL): TEXT rejects the byte and JSONB rejects its escaped
 * form. A submitted program can print it, and its output reaches both "judgeLogs" and the
 * client-facing "resultDetails", so without this a single NUL would make the verdict impossible
 * to persist. NUL is replaced with U+FFFD, which keeps it visible in a diff of the output.
 */
public final class PostgresText {

    private static final char NUL = '\u0000';
    private static final char REPLACEMENT = '\uFFFD';

    private PostgresText() {
    }

    public static String clean(String value) {
        return value == null || value.indexOf(NUL) < 0 ? value : value.replace(NUL, REPLACEMENT);
    }

    /** A copy of {@code json} with every string (keys included, at any depth) cleaned. */
    public static Map<String, Object> cleanJson(Map<String, Object> json) {
        if (json == null) {
            return null;
        }
        Map<String, Object> cleaned = new LinkedHashMap<>();
        json.forEach((key, value) -> cleaned.put(clean(key), cleanValue(value)));
        return cleaned;
    }

    @SuppressWarnings("unchecked")
    private static Object cleanValue(Object value) {
        if (value instanceof String text) {
            return clean(text);
        }
        if (value instanceof Map<?, ?> map) {
            return cleanJson((Map<String, Object>) map);
        }
        if (value instanceof List<?> list) {
            List<Object> cleaned = new ArrayList<>(list.size());
            list.forEach(item -> cleaned.add(cleanValue(item)));
            return cleaned;
        }
        return value;
    }
}
