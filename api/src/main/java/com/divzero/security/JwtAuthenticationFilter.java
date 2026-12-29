package com.divzero.security;

import com.divzero.repository.UserRepository;
import com.divzero.service.JwtService;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.List;
import java.util.Map;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.dao.DataAccessException;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;
import org.springframework.transaction.TransactionException;
import org.springframework.web.filter.OncePerRequestFilter;
import tools.jackson.databind.ObjectMapper;

@Slf4j
@Component
@RequiredArgsConstructor
public class JwtAuthenticationFilter extends OncePerRequestFilter {

    public static final String UNAVAILABLE_MESSAGE =
        "The server is not answering right now. Please try again in a minute.";

    private final JwtService jwtService;
    private final UserRepository userRepository;
    private final ObjectMapper objectMapper;

    @Override
    protected void doFilterInternal(
        HttpServletRequest request,
        HttpServletResponse response,
        FilterChain filterChain
    ) throws ServletException, IOException {
        try {
            authenticate(jwtService.extractToken(request.getHeader("Authorization")));
        } catch (DataAccessException | TransactionException error) {
            // The database cannot be asked who this is. Going on as "nobody" would answer 401, and
            // to the client that means: the session is over, sign out.
            log.error("Cannot look up the user of a request path={}", request.getRequestURI(), error);
            response.setStatus(HttpStatus.SERVICE_UNAVAILABLE.value());
            response.setContentType(MediaType.APPLICATION_JSON_VALUE);
            objectMapper.writeValue(response.getOutputStream(), Map.of("message", UNAVAILABLE_MESSAGE));
            return;
        }

        filterChain.doFilter(request, response);
    }

    private void authenticate(String token) {
        if (token != null && SecurityContextHolder.getContext().getAuthentication() == null) {
            jwtService.verify(token)
                .map(decoded -> {
                    String subject = decoded.getSubject();
                    return subject == null || subject.isBlank()
                        ? decoded.getClaim("id").asString()
                        : subject;
                })
                .flatMap(userRepository::findById)
                .ifPresent(user -> {
                    UsernamePasswordAuthenticationToken authentication =
                        new UsernamePasswordAuthenticationToken(
                            user.getId(),
                            null,
                            List.of(new SimpleGrantedAuthority("ROLE_" + user.getRole().name()))
                        );
                    authentication.setDetails(new VerifiedToken(
                        token,
                        new AuthenticatedUser(user.getId(), user.getName(), user.getUsername(), user.getRole())
                    ));
                    SecurityContextHolder.getContext().setAuthentication(authentication);
                });
        }
    }
}
