package com.divzero.sse;

import com.divzero.dto.SubmissionStatusResponse;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

/**
 * An SseEmitter that records what is written to it and exposes its lifecycle callbacks, so stream
 * behaviour can be asserted without a servlet container.
 */
public class RecordingSseEmitter extends SseEmitter {

    private final List<String> eventNames = new ArrayList<>();
    private final List<SubmissionStatusResponse> statuses = new ArrayList<>();
    private int comments;
    private volatile boolean completed;
    private volatile boolean failOnSend;

    private Runnable completionCallback;
    private Runnable timeoutCallback;
    private Consumer<Throwable> errorCallback;

    public RecordingSseEmitter() {
        super(60_000L);
    }

    @Override
    public synchronized void send(SseEventBuilder builder) throws IOException {
        if (failOnSend) {
            throw new IOException("client disconnected");
        }
        if (completed) {
            throw new IllegalStateException("emitter already completed");
        }
        for (var part : builder.build()) {
            Object data = part.getData();
            if (data instanceof SubmissionStatusResponse status) {
                statuses.add(status);
            } else if (data instanceof String text) {
                if (text.startsWith(":")) {
                    comments++;
                }
                for (String line : text.split("\n")) {
                    if (line.startsWith("event:")) {
                        eventNames.add(line.substring("event:".length()));
                    }
                }
            }
        }
    }

    @Override
    public synchronized void complete() {
        completed = true;
        if (completionCallback != null) {
            completionCallback.run();
        }
    }

    @Override
    public synchronized void onCompletion(Runnable callback) {
        this.completionCallback = callback;
    }

    @Override
    public synchronized void onTimeout(Runnable callback) {
        this.timeoutCallback = callback;
    }

    @Override
    public synchronized void onError(Consumer<Throwable> callback) {
        this.errorCallback = callback;
    }

    public void fireTimeout() {
        timeoutCallback.run();
    }

    public void fireError(Throwable error) {
        errorCallback.accept(error);
    }

    public void fireCompletion() {
        completionCallback.run();
    }

    public void failOnSend() {
        this.failOnSend = true;
    }

    public boolean isCompleted() {
        return completed;
    }

    public synchronized List<SubmissionStatusResponse> statuses() {
        return List.copyOf(statuses);
    }

    public synchronized List<String> eventNames() {
        return List.copyOf(eventNames);
    }

    public synchronized int comments() {
        return comments;
    }
}
