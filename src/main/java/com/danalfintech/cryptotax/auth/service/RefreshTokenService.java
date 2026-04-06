package com.danalfintech.cryptotax.auth.service;

import com.danalfintech.cryptotax.auth.dto.TokenResponse;
import com.danalfintech.cryptotax.global.error.BusinessException;
import com.danalfintech.cryptotax.global.error.ErrorCode;
import com.danalfintech.cryptotax.global.security.JwtProvider;
import com.danalfintech.cryptotax.member.entity.Member;
import com.danalfintech.cryptotax.member.entity.RefreshToken;
import com.danalfintech.cryptotax.member.repository.RefreshTokenRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Duration;
import java.time.LocalDateTime;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class RefreshTokenService {

    private final RefreshTokenRepository refreshTokenRepository;
    private final JwtProvider jwtProvider;

    @Transactional
    public String createRefreshToken(Member member) {
        String token = jwtProvider.createRefreshToken();
        RefreshToken refreshToken = RefreshToken.builder()
                .member(member)
                .token(token)
                .expiryDate(LocalDateTime.now().plus(Duration.ofMillis(jwtProvider.getRefreshTokenExpiry())))
                .build();
        refreshTokenRepository.save(refreshToken);
        return token;
    }

    @Transactional
    public TokenResponse refreshAccessToken(String refreshTokenStr) {
        RefreshToken refreshToken = refreshTokenRepository.findByToken(refreshTokenStr)
                .orElseThrow(() -> new BusinessException(ErrorCode.INVALID_REFRESH_TOKEN));

        if (refreshToken.isExpired()) {
            refreshTokenRepository.delete(refreshToken);
            throw new BusinessException(ErrorCode.EXPIRED_REFRESH_TOKEN);
        }

        Member member = refreshToken.getMember();
        String newAccessToken = jwtProvider.createAccessToken(member.getId(), member.getEmail(), member.getRole().name());

        return new TokenResponse(newAccessToken, refreshTokenStr, jwtProvider.getAccessTokenExpiry());
    }

    @Transactional
    public void logout(String refreshTokenStr) {
        refreshTokenRepository.deleteByToken(refreshTokenStr);
    }

    @Transactional
    public void logoutAllDevices(Member member) {
        refreshTokenRepository.deleteAllByMember(member);
    }
}