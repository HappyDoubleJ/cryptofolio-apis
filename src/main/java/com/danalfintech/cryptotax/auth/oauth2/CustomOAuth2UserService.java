package com.danalfintech.cryptotax.auth.oauth2;

import com.danalfintech.cryptotax.auth.oauth2.userinfo.OAuthUserInfo;
import com.danalfintech.cryptotax.auth.oauth2.userinfo.OAuthUserInfoFactory;
import com.danalfintech.cryptotax.member.entity.Member;
import com.danalfintech.cryptotax.member.entity.Role;
import com.danalfintech.cryptotax.member.entity.SocialAccount;
import com.danalfintech.cryptotax.member.entity.SocialProvider;
import com.danalfintech.cryptotax.member.repository.MemberRepository;
import com.danalfintech.cryptotax.member.repository.SocialAccountRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.oauth2.client.userinfo.DefaultOAuth2UserService;
import org.springframework.security.oauth2.client.userinfo.OAuth2UserRequest;
import org.springframework.security.oauth2.core.OAuth2AuthenticationException;
import org.springframework.security.oauth2.core.user.OAuth2User;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Collections;
import java.util.Optional;

@Service
@RequiredArgsConstructor
public class CustomOAuth2UserService extends DefaultOAuth2UserService {

    private final MemberRepository memberRepository;
    private final SocialAccountRepository socialAccountRepository;

    @Override
    @Transactional
    public OAuth2User loadUser(OAuth2UserRequest request) throws OAuth2AuthenticationException {
        OAuth2User oAuth2User = super.loadUser(request);

        String registrationId = request.getClientRegistration().getRegistrationId();
        SocialProvider provider = SocialProvider.valueOf(registrationId.toUpperCase());

        OAuthUserInfo userInfo = OAuthUserInfoFactory.create(provider, oAuth2User.getAttributes());

        Member member = processOAuthLogin(provider, userInfo);

        return new CustomOAuth2User(
                member,
                oAuth2User.getAttributes(),
                Collections.singleton(new SimpleGrantedAuthority("ROLE_" + member.getRole().name()))
        );
    }

    private Member processOAuthLogin(SocialProvider provider, OAuthUserInfo userInfo) {
        validateRequiredFields(userInfo);

        Optional<SocialAccount> existingSocial =
                socialAccountRepository.findByProviderAndProviderId(provider, userInfo.getProviderId());
        if (existingSocial.isPresent()) {
            return existingSocial.get().getMember();
        }

        Optional<Member> existingMember = memberRepository.findByEmailAndDeletedFalse(userInfo.getEmail());
        if (existingMember.isPresent()) {
            Member member = existingMember.get();
            if (!member.getSocialAccounts().isEmpty()) {
                throw new OAuth2AuthenticationException("이미 가입된 이메일입니다. 기존 로그인 수단으로 이용해주세요.");
            }

            member.addSocialAccount(createSocialAccount(provider, userInfo));
            return member;
        }

        Member newMember = Member.builder()
                .email(userInfo.getEmail())
                .nickname(resolveNickname(userInfo))
                .role(Role.USER)
                .build();
        memberRepository.save(newMember);

        newMember.addSocialAccount(createSocialAccount(provider, userInfo));

        return newMember;
    }

    private void validateRequiredFields(OAuthUserInfo userInfo) {
        if (isBlank(userInfo.getEmail())) {
            throw new OAuth2AuthenticationException("카카오 이메일 정보가 필요합니다.");
        }
    }

    private SocialAccount createSocialAccount(SocialProvider provider, OAuthUserInfo userInfo) {
        return SocialAccount.builder()
                .provider(provider)
                .providerId(userInfo.getProviderId())
                .build();
    }

    private String resolveNickname(OAuthUserInfo userInfo) {
        if (!isBlank(userInfo.getNickname())) {
            return userInfo.getNickname();
        }
        return "user_" + userInfo.getProviderId();
    }

    private boolean isBlank(String value) {
        return value == null || value.isBlank();
    }
}
