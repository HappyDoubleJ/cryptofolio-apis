package com.danalfintech.cryptotax.member.service;

import com.danalfintech.cryptotax.auth.service.RefreshTokenService;
import com.danalfintech.cryptotax.global.error.BusinessException;
import com.danalfintech.cryptotax.global.error.ErrorCode;
import com.danalfintech.cryptotax.member.dto.*;
import com.danalfintech.cryptotax.member.entity.Member;
import com.danalfintech.cryptotax.member.entity.SocialProvider;
import com.danalfintech.cryptotax.member.repository.MemberRepository;
import com.danalfintech.cryptotax.member.repository.SocialAccountRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class MemberService {

    private final MemberRepository memberRepository;
    private final SocialAccountRepository socialAccountRepository;
    private final RefreshTokenService refreshTokenService;
    private final PasswordEncoder passwordEncoder;

    public MemberProfileResponse getMyProfile(String email) {
        Member member = findMemberByEmail(email);
        return MemberProfileResponse.from(member);
    }

    @Transactional
    public void updateNickname(String email, UpdateNicknameRequest request) {
        Member member = findMemberByEmail(email);
        member.updateNickname(request.nickname());
    }

    @Transactional
    public void changePassword(String email, ChangePasswordRequest request) {
        Member member = findMemberByEmail(email);

        if (!member.hasPassword()) {
            throw new BusinessException(ErrorCode.SOCIAL_LOGIN_ONLY);
        }

        if (!passwordEncoder.matches(request.currentPassword(), member.getPassword())) {
            throw new BusinessException(ErrorCode.PASSWORD_MISMATCH);
        }

        if (passwordEncoder.matches(request.newPassword(), member.getPassword())) {
            throw new BusinessException(ErrorCode.SAME_PASSWORD);
        }

        member.updatePassword(passwordEncoder.encode(request.newPassword()));
        refreshTokenService.logoutAllDevices(member);
    }

    @Transactional
    public void withdraw(String email) {
        Member member = findMemberByEmail(email);
        refreshTokenService.logoutAllDevices(member);
        socialAccountRepository.deleteAllByMember(member);
        member.withdraw();
    }

    public List<SocialAccountResponse> getSocialAccounts(String email) {
        Member member = findMemberByEmail(email);
        return socialAccountRepository.findAllByMember(member).stream()
                .map(SocialAccountResponse::from)
                .toList();
    }

    @Transactional
    public void unlinkSocialAccount(String email, String providerName) {
        Member member = findMemberByEmail(email);
        SocialProvider provider = SocialProvider.valueOf(providerName.toUpperCase());

        long socialCount = socialAccountRepository.countByMember(member);
        if (socialCount <= 1 && !member.hasPassword()) {
            throw new BusinessException(ErrorCode.CANNOT_UNLINK_SOCIAL);
        }

        socialAccountRepository.deleteByMemberAndProvider(member, provider);
    }

    private Member findMemberByEmail(String email) {
        return memberRepository.findByEmailAndDeletedFalse(email)
                .orElseThrow(() -> new BusinessException(ErrorCode.MEMBER_NOT_FOUND));
    }
}
