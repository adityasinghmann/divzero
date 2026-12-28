package com.divzero.entity;

/** The languages a submission can be written in. The id is what the API, the events and the database use. */
public enum Language {
    CPP("cpp", "main.cpp"),
    JAVA("java", "Main.java"),
    PYTHON("python", "main.py");

    private final String id;
    private final String sourceFile;

    Language(String id, String sourceFile) {
        this.id = id;
        this.sourceFile = sourceFile;
    }

    public String id() {
        return id;
    }

    /** The name the source is saved under; for Java it decides the name of the public class. */
    public String sourceFile() {
        return sourceFile;
    }

    /** @throws IllegalArgumentException for an unknown id, which the API never lets through */
    public static Language of(String id) {
        for (Language language : values()) {
            if (language.id.equals(id)) {
                return language;
            }
        }
        throw new IllegalArgumentException("Unknown language " + id);
    }
}
