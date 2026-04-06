package com.danalfintech.cryptotax.auth.oauth2;

import com.danalfintech.cryptotax.auth.service.RefreshTokenService;
import com.danalfintech.cryptotax.global.security.JwtProvider;
import com.danalfintech.cryptotax.member.entity.Member;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.security.core.Authentication;
import org.springframework.security.web.authentication.SimpleUrlAuthenticationSuccessHandler;
import org.springframework.stereotype.Component;
import org.springframework.web.util.UriComponentsBuilder;

import java.io.IOException;

@Component
@RequiredArgsConstructor
public class OAuth2SuccessHandler extends SimpleUrlAuthenticationSuccessHandler {

    private static final String WEB_MODE_ATTR = "oauth2_redirect_mode";
    private static final String WEB_CALLBACK_PATH = "/index.html";

    private final JwtProvider jwtProvider;
    private final RefreshTokenService refreshTokenService;

    @Value("${app.oauth2.redirect-uri:cryptofolio://oauth/callback}")
    private String mobileRedirectUri;

    @Override
    public void onAuthenticationSuccess(HttpServletRequest request,
                                        HttpServletResponse response,
                                        Authentication authentication) throws IOException {
        CustomOAuth2User oAuth2User = (CustomOAuth2User) authentication.getPrincipal();
        Member member = oAuth2User.getMember();

        String accessToken = jwtProvider.createAccessToken(member.getId(), member.getEmail(), member.getRole().name());
        String refreshToken = refreshTokenService.createRefreshToken(member);

        String redirectUri = resolveRedirectUri(request);

        String targetUrl = UriComponentsBuilder.fromUriString(redirectUri)
                .queryParam("accessToken", accessToken)
                .queryParam("refreshToken", refreshToken)
                .build().toUriString();

        clearSession(request);
        getRedirectStrategy().sendRedirect(request, response, targetUrl);
    }

    private String resolveRedirectUri(HttpServletRequest request) {
        HttpSession session = request.getSession(false);
        if (session != null && "web".equals(session.getAttribute(WEB_MODE_ATTR))) {
            return WEB_CALLBACK_PATH;
        }
        return mobileRedirectUri;
    }

    private void clearSession(HttpServletRequest request) {
        HttpSession session = request.getSession(false);
        if (session != null) {
            session.removeAttribute(WEB_MODE_ATTR);
        }
    }
}
