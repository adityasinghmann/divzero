package com.divzero.config;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.hibernate.cfg.AvailableSettings;
import org.hibernate.type.format.jackson.JacksonJsonFormatMapper;
import org.springframework.boot.autoconfigure.orm.jpa.HibernatePropertiesCustomizer;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * JSONB columns ("resultDetails", the outbox "payload") are read and written with the
 * application's ObjectMapper, the same one that serializes HTTP and SSE responses.
 *
 * <p>Left alone, Hibernate builds its own ObjectMapper and registers every Jackson module found
 * on the classpath. What a JSONB column turns into then depends on unrelated dependencies: with
 * jackson-module-scala present (it arrives with Kafka's broker artifacts), nested JSON objects
 * came back as Scala collections instead of Java maps and lists.
 */
@Configuration
public class JpaJsonConfig {

    @Bean
    public HibernatePropertiesCustomizer jsonFormatMapperCustomizer(ObjectMapper objectMapper) {
        return properties -> properties.put(
            AvailableSettings.JSON_FORMAT_MAPPER,
            new JacksonJsonFormatMapper(objectMapper)
        );
    }
}
