package com.danalfintech.cryptotax.auth.oauth2.userinfo;

import com.danalfintech.cryptotax.member.entity.SocialProvider;

import java.util.Map;

public class OAuthUserInfoFactory {

    private OAuthUserInfoFactory() {}

    public static OAuthUserInfo create(SocialProvider provider, Map<String, Object> attributes) {
        return switch (provider) {
            case KAKAO -> new KakaoUserInfo(attributes);
            case GOOGLE -> new GoogleUserInfo(attributes);
            case NAVER -> new NaverUserInfo(attributes);
        };
    }
}
