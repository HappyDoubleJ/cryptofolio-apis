package com.danalfintech.cryptotax.auth.service;

import com.danalfintech.cryptotax.auth.dto.LoginRequest;
import com.danalfintech.cryptotax.auth.dto.RegisterRequest;
import com.danalfintech.cryptotax.auth.dto.TokenResponse;
import com.danalfintech.cryptotax.global.error.BusinessException;
import com.danalfintech.cryptotax.global.error.ErrorCode;
import com.danalfintech.cryptotax.global.security.JwtProvider;
import com.danalfintech.cryptotax.member.entity.Member;
import com.danalfintech.cryptotax.member.entity.Role;
import com.danalfintech.cryptotax.member.repository.MemberRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class AuthService {

    private final MemberRepository memberRepository;
    private final PasswordEncoder passwordEncoder;
    private final JwtProvider jwtProvider;
    private final RefreshTokenService refreshTokenService;

    @Transactional
    public TokenResponse register(RegisterRequest request) {
        if (memberRepository.existsByEmailAndDeletedFalse(request.email())) {
            throw new BusinessException(ErrorCode.DUPLICATE_EMAIL);
        }

        Member member = Member.builder()
                .email(request.email())
                .nickname(request.nickname())
                .password(passwordEncoder.encode(request.password()))
                .role(Role.USER)
                .build();
        memberRepository.save(member);

        return issueTokens(member);
    }

    @Transactional
    public TokenResponse login(LoginRequest request) {
        Member member = memberRepository.findByEmailAndDeletedFalse(request.email())
                .orElseThrow(() -> new BusinessException(ErrorCode.LOGIN_FAILED));

        if (!member.hasPassword()) {
            throw new BusinessException(ErrorCode.SOCIAL_LOGIN_ONLY);
        }

        if (!passwordEncoder.matches(request.password(), member.getPassword())) {
            throw new BusinessException(ErrorCode.LOGIN_FAILED);
        }

        return issueTokens(member);
    }

    private TokenResponse issueTokens(Member member) {
        String accessToken = jwtProvider.createAccessToken(member.getId(), member.getEmail(), member.getRole().name());
        String refreshToken = refreshTokenService.createRefreshToken(member);
        return new TokenResponse(accessToken, refreshToken, jwtProvider.getAccessTokenExpiry());
    }
}