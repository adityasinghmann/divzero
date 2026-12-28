package com.divzero.util;

/** Shortens text that a submitted program controls, so that no program can make a result too large. */
public final class Excerpt {

    private Excerpt() {
    }

    /** At most {@code max} characters from the start, and a note of how many are missing. */
    public static String start(String text, int max) {
        if (text == null || text.length() <= max) {
            return text;
        }
        // Never between the halves of a surrogate pair: half of one cannot be written as UTF-8.
        int end = Character.isHighSurrogate(text.charAt(max - 1)) ? max - 1 : max;
        return text.substring(0, end) + "\n... (" + (text.length() - end) + " more characters)";
    }

    /** At most {@code max} characters from the end, and a note of how many are missing. */
    public static String end(String text, int max) {
        if (text == null || text.length() <= max) {
            return text;
        }
        int from = text.length() - max;
        if (Character.isLowSurrogate(text.charAt(from))) {
            from++;
        }
        return "(" + from + " earlier characters) ...\n" + text.substring(from);
    }
}
