package com.danalfintech.cryptotax.auth.oauth2.userinfo;

public interface OAuthUserInfo {
    String getProviderId();
    String getEmail();
    String getNickname();
}
