package com.divzero;

import com.divzero.config.AppProperties;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.scheduling.annotation.EnableScheduling;

@SpringBootApplication
@EnableConfigurationProperties(AppProperties.class)
// Drives the SSE heartbeat in SubmissionStatusStreamServiceImpl.
@EnableScheduling
public class DivZeroApplication {

    public static void main(String[] args) {
        SpringApplication.run(DivZeroApplication.class, args);
    }
}
