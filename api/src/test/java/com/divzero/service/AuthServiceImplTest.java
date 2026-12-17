package com.divzero.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.divzero.config.AppProperties;
import com.divzero.entity.Role;
import com.divzero.entity.UserEntity;
import com.divzero.repository.UserRepository;
import com.divzero.security.AuthenticatedUser;
import com.divzero.security.VerifiedToken;
import com.divzero.service.impl.AuthServiceImpl;
import com.divzero.service.impl.JwtServiceImpl;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.crypto.password.PasswordEncoder;

/** When the user already resolved by JwtAuthenticationFilter may stand in for a database lookup. */
class AuthServiceImplTest {

    private final UserRepository userRepository = mock(UserRepository.class);
    private JwtService jwtService;
    private AuthService authService;

    @BeforeEach
    void setUp() {
        AppProperties properties = new AppProperties();
        properties.getJwt().setSecret("auth-service-test-secret-0123456789abcdef");
        jwtService = new JwtServiceImpl(properties);
        authService = new AuthServiceImpl(userRepository, mock(PasswordEncoder.class), jwtService);
    }

    @AfterEach
    void clearContext() {
        SecurityContextHolder.clearContext();
    }

    private UserEntity user(String id) {
        UserEntity user = UserEntity.builder()
            .id(id).name(id).username(id).password("hashed").role(Role.USER).build();
        when(userRepository.findById(id)).thenReturn(Optional.of(user));
        return user;
    }

    private void requestAuthenticatedAs(String token, String userId) {
        UsernamePasswordAuthenticationToken authentication =
            new UsernamePasswordAuthenticationToken(userId, null, List.of());
        authentication.setDetails(new VerifiedToken(token, new AuthenticatedUser(userId, userId, userId, Role.USER)));
        SecurityContextHolder.getContext().setAuthentication(authentication);
    }

    @Test
    @DisplayName("the token the filter verified is not looked up again")
    void reusesTheFiltersResult() {
        String token = jwtService.generateToken(user("ada"));
        requestAuthenticatedAs(token, "ada");

        assertThat(authService.authenticate("Bearer " + token)).map(AuthenticatedUser::id).contains("ada");
        verify(userRepository, never()).findById(any());
    }

    @Test
    @DisplayName("a different token is verified on its own, never answered with the request's user")
    void otherTokenIsNotConfusedWithTheRequests() {
        requestAuthenticatedAs(jwtService.generateToken(user("ada")), "ada");
        String other = jwtService.generateToken(user("otto"));

        assertThat(authService.authenticate("Bearer " + other)).map(AuthenticatedUser::id).contains("otto");
        assertThat(authService.authenticate("Bearer garbage")).isEmpty();
        assertThat(authService.authenticate(null)).isEmpty();
    }

    @Test
    @DisplayName("without a request context the token is verified and the user loaded")
    void fallsBackToTheDatabase() {
        String token = jwtService.generateToken(user("ada"));

        assertThat(authService.authenticate(token)).map(AuthenticatedUser::id).contains("ada");
        verify(userRepository).findById("ada");
    }

    @Test
    @DisplayName("the verified token never shows up in a log line")
    void tokenIsNotPrinted() {
        requestAuthenticatedAs("secret-token", "ada");
        assertThat(SecurityContextHolder.getContext().getAuthentication().toString()).doesNotContain("secret-token");
    }
}
