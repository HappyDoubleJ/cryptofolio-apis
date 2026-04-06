package com.danalfintech.cryptotax.auth.controller;

import com.danalfintech.cryptotax.auth.dto.RefreshRequest;
import com.danalfintech.cryptotax.auth.dto.TokenResponse;
import com.danalfintech.cryptotax.auth.service.RefreshTokenService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.io.IOException;

@RestController
@RequestMapping("/auth")
@RequiredArgsConstructor
public class AuthController {

    private static final String WEB_MODE_ATTR = "oauth2_redirect_mode";

    private final RefreshTokenService refreshTokenService;

    @GetMapping("/login/kakao")
    public void webKakaoLogin(HttpServletRequest request, HttpServletResponse response) throws IOException {
        request.getSession().setAttribute(WEB_MODE_ATTR, "web");
        response.sendRedirect("/oauth2/authorization/kakao");
    }

    @PostMapping("/refresh")
    public ResponseEntity<TokenResponse> refresh(@Valid @RequestBody RefreshRequest request) {
        TokenResponse response = refreshTokenService.refreshAccessToken(request.refreshToken());
        return ResponseEntity.ok(response);
    }

    @PostMapping("/logout")
    public ResponseEntity<Void> logout(@RequestBody RefreshRequest request) {
        refreshTokenService.logout(request.refreshToken());
        return ResponseEntity.ok().build();
    }
}
