package com.divzero.config;

import java.time.Duration;
import java.util.HashMap;
import java.util.Map;
import lombok.RequiredArgsConstructor;
import org.springframework.cache.annotation.CachingConfigurer;
import org.springframework.cache.annotation.EnableCaching;
import org.springframework.cache.interceptor.CacheErrorHandler;
import org.springframework.cache.interceptor.LoggingCacheErrorHandler;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.Ordered;
import org.springframework.data.redis.cache.RedisCacheConfiguration;
import org.springframework.data.redis.cache.RedisCacheManager;
import org.springframework.data.redis.connection.RedisConnectionFactory;
import org.springframework.data.redis.serializer.GenericJackson2JsonRedisSerializer;
import org.springframework.data.redis.serializer.RedisSerializationContext;

@Configuration
// Outside the transaction interceptor (which runs at LOWEST_PRECEDENCE), so a cache hit neither
// opens a transaction nor takes a connection from the pool.
@EnableCaching(order = Ordered.LOWEST_PRECEDENCE - 1)
@RequiredArgsConstructor
public class CacheConfig implements CachingConfigurer {

    private final AppProperties appProperties;

    @Bean
    public RedisCacheManager cacheManager(RedisConnectionFactory redisConnectionFactory) {
        GenericJackson2JsonRedisSerializer serializer = new GenericJackson2JsonRedisSerializer();
        RedisCacheConfiguration defaults = RedisCacheConfiguration.defaultCacheConfig()
            .disableCachingNullValues()
            .serializeValuesWith(RedisSerializationContext.SerializationPair.fromSerializer(serializer));

        Map<String, RedisCacheConfiguration> cacheConfigurations = new HashMap<>();
        cacheConfigurations.put(
            CacheNames.PROBLEM_LIST,
            defaults.entryTtl(Duration.ofSeconds(appProperties.getCache().getProblemListTtlSeconds()))
        );
        cacheConfigurations.put(
            CacheNames.PROBLEM_DETAILS,
            defaults.entryTtl(Duration.ofSeconds(appProperties.getCache().getProblemDetailsTtlSeconds()))
        );
        cacheConfigurations.put(
            CacheNames.LEADERBOARD,
            defaults.entryTtl(Duration.ofSeconds(appProperties.getCache().getLeaderboardTtlSeconds()))
        );

        // Deliberately not transactionAware(). Cached reads are only reached from read-only GET
        // paths, so there is nothing to roll back, and evictions are already deferred to
        // afterCommit by CacheInvalidationServiceImpl. A transaction-aware decorator would only
        // move @Cacheable puts into afterCommit, outside the error handler below, where a Redis
        // failure escapes from the commit and turns a successful read into a 500.
        return RedisCacheManager.builder(redisConnectionFactory)
            .cacheDefaults(defaults)
            .withInitialCacheConfigurations(cacheConfigurations)
            .build();
    }

    /**
     * Logs and swallows cache failures so an unreachable Redis degrades reads to the database
     * instead of failing them. It has to be supplied through CachingConfigurer: the caching
     * infrastructure does not pick up a plain CacheErrorHandler bean, so declared as one it was
     * silently ignored and every cached read answered 500 while Redis was down.
     */
    @Override
    @Bean
    public CacheErrorHandler errorHandler() {
        return new LoggingCacheErrorHandler(true);
    }
}
