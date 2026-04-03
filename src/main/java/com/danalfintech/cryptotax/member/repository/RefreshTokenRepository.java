package com.danalfintech.cryptotax.member.repository;

import com.danalfintech.cryptotax.member.entity.Member;
import com.danalfintech.cryptotax.member.entity.RefreshToken;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface RefreshTokenRepository extends JpaRepository<RefreshToken, Long> {

    Optional<RefreshToken> findByToken(String token);

    void deleteAllByMember(Member member);

    void deleteByToken(String token);
}