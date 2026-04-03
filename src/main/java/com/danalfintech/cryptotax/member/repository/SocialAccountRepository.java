package com.danalfintech.cryptotax.member.repository;

import com.danalfintech.cryptotax.member.entity.Member;
import com.danalfintech.cryptotax.member.entity.SocialAccount;
import com.danalfintech.cryptotax.member.entity.SocialProvider;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface SocialAccountRepository extends JpaRepository<SocialAccount, Long> {

    Optional<SocialAccount> findByProviderAndProviderId(SocialProvider provider, String providerId);

    List<SocialAccount> findAllByMember(Member member);

    long countByMember(Member member);

    void deleteAllByMember(Member member);

    void deleteByMemberAndProvider(Member member, SocialProvider provider);
}