package com.danalfintech.cryptotax.member.dto;

import com.danalfintech.cryptotax.member.entity.Member;

public record MemberProfileResponse(
        String email,
        String nickname,
        boolean hasPassword,
        int socialAccountCount
) {
    public static MemberProfileResponse from(Member member) {
        return new MemberProfileResponse(
                member.getEmail(),
                member.getNickname(),
                member.hasPassword(),
                member.getSocialAccounts().size()
        );
    }
}
