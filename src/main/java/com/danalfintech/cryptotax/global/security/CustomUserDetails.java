package com.danalfintech.cryptotax.global.security;

import lombok.Getter;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.userdetails.UserDetails;

import java.util.Collection;
import java.util.List;

public class CustomUserDetails implements UserDetails {

    private final Long userId;
    // 우리 비즈니스 코드용 — 가독성을 위해 유지
    private final String email;
    private final String role;

    public CustomUserDetails(Long userId, String email, String role) {
        this.userId = userId;
        this.email = email;
        this.role = role;
    }

    public String getUserId() {
        return String.valueOf(userId);
    }

    public Long getId() {
        return userId;
    }

    public String getEmail() {return email; } // 우리 비즈니스 코드용 — 가독성을 위해 유지

    public String getRole() {
        return role;
    }

    @Override
    public Collection<? extends GrantedAuthority> getAuthorities() {
        return List.of(new SimpleGrantedAuthority("ROLE_" + role));
    }

    @Override
    public String getPassword() {
        return null;
    }

    @Override
    public String getUsername() {
        return email;
    } // Spring Security용 — 내부적으로 이걸 호출함
    //IDE가 찾는 범위: "우리 프로젝트 코드"에서 누가 호출하는가
    //getUsername()을 직접 호출하는 코드가 없으니 "사용처 없음"
    //실제로 호출하는 곳: Spring Security 프레임워크 내부
    // 우리 프로젝트가 아니라 spring-security-core.jar 안에서 호출
    //IDE의 "프로젝트 파일에서" 검색에 안 잡히는 것

}
