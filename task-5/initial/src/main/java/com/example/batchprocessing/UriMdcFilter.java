package com.example.batchprocessing;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.slf4j.MDC;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;

@Component
public class UriMdcFilter extends OncePerRequestFilter {

    private static final String URI_KEY = "uri";

    @Override
    protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain) throws ServletException, IOException {
        try {
            MDC.put(URI_KEY, req.getRequestURI());
            chain.doFilter(req, res);
        } finally {
            MDC.remove(URI_KEY);
        }
    }
}
