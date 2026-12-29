package com.divzero.config;

import com.divzero.dto.LeaderboardEntryResponse;
import com.divzero.dto.ProblemDetailsResponse;
import com.divzero.dto.ProblemResponse;
import java.time.Duration;
import java.util.List;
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
import org.springframework.data.redis.serializer.JacksonJsonRedisSerializer;
import org.springframework.data.redis.serializer.RedisSerializationContext;
import org.springframework.data.redis.serializer.RedisSerializer;
import tools.jackson.core.type.TypeReference;
import tools.jackson.databind.json.JsonMapper;

@Configuration
// Outside the transaction interceptor (which runs at LOWEST_PRECEDENCE), so a cache hit neither
// opens a transaction nor takes a connection from the pool.
@EnableCaching(order = Ordered.LOWEST_PRECEDENCE - 1)
@RequiredArgsConstructor
public class CacheConfig implements CachingConfigurer {

    private final AppProperties appProperties;

    /**
     * Every cache holds one known type, so the entries carry no class names. With them, whoever
     * can write to Redis could choose which classes the API creates.
     */
    @Bean
    public RedisCacheManager cacheManager(RedisConnectionFactory redisConnectionFactory, JsonMapper jsonMapper) {
        AppProperties.Cache ttl = appProperties.getCache();
        Map<String, RedisCacheConfiguration> cacheConfigurations = Map.of(
            CacheNames.PROBLEM_LIST,
            cache(jsonMapper, new TypeReference<List<ProblemResponse>>() { }, ttl.getProblemListTtlSeconds()),
            CacheNames.PROBLEM_DETAILS,
            cache(jsonMapper, new TypeReference<ProblemDetailsResponse>() { }, ttl.getProblemDetailsTtlSeconds()),
            CacheNames.LEADERBOARD,
            cache(jsonMapper, new TypeReference<List<LeaderboardEntryResponse>>() { }, ttl.getLeaderboardTtlSeconds())
        );

        // Deliberately not transactionAware(). Cached reads are only reached from read-only GET
        // paths, so there is nothing to roll back, and evictions are already deferred to
        // afterCommit by CacheInvalidationServiceImpl. A transaction-aware decorator would only
        // move @Cacheable puts into afterCommit, outside the error handler below, where a Redis
        // failure escapes from the commit and turns a successful read into a 500.
        return RedisCacheManager.builder(redisConnectionFactory)
            .withInitialCacheConfigurations(cacheConfigurations)
            .disableCreateOnMissingCache()
            .build();
    }

    private static RedisCacheConfiguration cache(JsonMapper jsonMapper, TypeReference<?> type, long ttlSeconds) {
        RedisSerializer<Object> serializer = new JacksonJsonRedisSerializer<>(jsonMapper, jsonMapper.constructType(type));
        return RedisCacheConfiguration.defaultCacheConfig()
            .disableCachingNullValues()
            .serializeValuesWith(RedisSerializationContext.SerializationPair.fromSerializer(serializer))
            .entryTtl(Duration.ofSeconds(ttlSeconds));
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
