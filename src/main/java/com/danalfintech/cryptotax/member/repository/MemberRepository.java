package com.danalfintech.cryptotax.member.repository;

import com.danalfintech.cryptotax.member.entity.Member;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface MemberRepository extends JpaRepository<Member, Long> {

    Optional<Member> findByEmailAndDeletedFalse(String email);

    Optional<Member> findByIdAndDeletedFalse(Long id);

    boolean existsByEmailAndDeletedFalse(String email);
}