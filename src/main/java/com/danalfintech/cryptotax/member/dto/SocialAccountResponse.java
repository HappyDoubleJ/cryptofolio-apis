package com.danalfintech.cryptotax.member.dto;

import com.danalfintech.cryptotax.member.entity.SocialAccount;

public record SocialAccountResponse(
        String provider,
        String createdAt
) {
    public static SocialAccountResponse from(SocialAccount socialAccount) {
        return new SocialAccountResponse(
                socialAccount.getProvider().name(),
                socialAccount.getCreatedAt().toString()
        );
    }
}
