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
        Optional<SocialAccount> existingSocial =
                socialAccountRepository.findByProviderAndProviderId(provider, userInfo.getProviderId());
        if (existingSocial.isPresent()) {
            return existingSocial.get().getMember();
        }

        Optional<Member> existingMember = memberRepository.findByEmailAndDeletedFalse(userInfo.getEmail());
        if (existingMember.isPresent()) {
            Member member = existingMember.get();
            SocialAccount newSocial = SocialAccount.builder()
                    .provider(provider)
                    .providerId(userInfo.getProviderId())
                    .build();
            member.addSocialAccount(newSocial);
            return member;
        }

        Member newMember = Member.builder()
                .email(userInfo.getEmail())
                .nickname(userInfo.getNickname())
                .role(Role.USER)
                .build();
        memberRepository.save(newMember);

        SocialAccount social = SocialAccount.builder()
                .provider(provider)
                .providerId(userInfo.getProviderId())
                .build();
        newMember.addSocialAccount(social);

        return newMember;
    }
}
