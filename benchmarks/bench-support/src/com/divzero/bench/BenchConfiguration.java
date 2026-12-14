package com.divzero.bench;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.config.BeanPostProcessor;
import org.springframework.cache.CacheManager;
import org.springframework.cache.support.NoOpCacheManager;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.core.env.Environment;
import org.springframework.kafka.config.ConcurrentKafkaListenerContainerFactory;
import org.springframework.kafka.listener.ConcurrentMessageListenerContainer;

/**
 * Benchmark-only switches. Never part of the production jar: this class is compiled separately
 * (benchmarks/bench-support/build.sh) and only reaches the classpath when the bench launcher adds
 * it with -Dloader.path. It is component-scanned because it lives under com.divzero, and it is
 * inert unless the "bench" profile is active.
 *
 * <ul>
 *   <li>{@code bench.judge-listener-concurrency} (0 = leave the app alone). KafkaConfig builds its
 *       own listener container factory and never sets a concurrency, and Boot's
 *       spring.kafka.listener.concurrency is not applied to a user-defined factory, so without
 *       this hook the judge listener always runs one consumer thread.</li>
 *   <li>{@code bench.cache-mode=none} replaces the application's RedisCacheManager with
 *       NoOpCacheManager, which is exactly what {@code spring.cache.type=none} would install.
 *       spring.cache.type alone has no effect here: CacheConfig declares its own CacheManager
 *       bean, so Boot's cache auto-configuration (the only reader of spring.cache.type) backs
 *       off.</li>
 * </ul>
 */
@Configuration(proxyBeanMethods = false)
@Profile("bench")
public class BenchConfiguration {

    private static final Logger log = LoggerFactory.getLogger(BenchConfiguration.class);

    @Bean
    static BeanPostProcessor benchJudgeListenerConcurrency(Environment environment) {
        return new BeanPostProcessor() {
            @Override
            @SuppressWarnings({"unchecked", "rawtypes"})
            public Object postProcessAfterInitialization(Object bean, String beanName) {
                if (!(bean instanceof ConcurrentKafkaListenerContainerFactory<?, ?> factory)) {
                    return bean;
                }
                int concurrency = environment.getProperty("bench.judge-listener-concurrency", Integer.class, 0);
                if (concurrency <= 0) {
                    return bean;
                }
                String judgeGroup = environment.getProperty("app.kafka.judge-group-id", "divzero-judge-workers");
                ((ConcurrentKafkaListenerContainerFactory) factory).setContainerCustomizer(container -> {
                    ConcurrentMessageListenerContainer<?, ?> concurrent = (ConcurrentMessageListenerContainer<?, ?>) container;
                    if (judgeGroup.equals(concurrent.getGroupId())) {
                        concurrent.setConcurrency(concurrency);
                        log.info("[bench] judge listener concurrency set to {} (group {})", concurrency, judgeGroup);
                    }
                });
                return bean;
            }
        };
    }

    @Bean
    static BeanPostProcessor benchCacheMode(Environment environment) {
        return new BeanPostProcessor() {
            @Override
            public Object postProcessAfterInitialization(Object bean, String beanName) {
                if (bean instanceof CacheManager
                    && !(bean instanceof NoOpCacheManager)
                    && "none".equalsIgnoreCase(environment.getProperty("bench.cache-mode", "redis"))) {
                    log.info("[bench] cache disabled: replacing {} ({}) with NoOpCacheManager",
                        beanName, bean.getClass().getSimpleName());
                    return new NoOpCacheManager();
                }
                return bean;
            }
        };
    }
}
