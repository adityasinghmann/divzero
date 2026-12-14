package com.divzero.sse;

import org.springframework.stereotype.Component;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

/** A seam so tests can observe what a stream writes without a servlet container. */
@Component
public class SseEmitterFactory {

    public SseEmitter create(long timeoutMs) {
        return new SseEmitter(timeoutMs);
    }
}
