package com.danalfintech.cryptotax.member.controller;

import com.danalfintech.cryptotax.global.security.CustomUserDetails;
import com.danalfintech.cryptotax.member.dto.*;
import com.danalfintech.cryptotax.member.service.MemberService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/members")
@RequiredArgsConstructor
public class MemberController {

    private final MemberService memberService;

    @GetMapping("/me")
    public ResponseEntity<MemberProfileResponse> getMyProfile(
            @AuthenticationPrincipal CustomUserDetails userDetails) {
        return ResponseEntity.ok(memberService.getMyProfile(userDetails.getEmail()));
    }

    @PutMapping("/me")
    public ResponseEntity<Void> updateNickname(
            @AuthenticationPrincipal CustomUserDetails userDetails,
            @Valid @RequestBody UpdateNicknameRequest request) {
        memberService.updateNickname(userDetails.getEmail(), request);
        return ResponseEntity.ok().build();
    }

    @PutMapping("/me/password")
    public ResponseEntity<Void> changePassword(
            @AuthenticationPrincipal CustomUserDetails userDetails,
            @Valid @RequestBody ChangePasswordRequest request) {
        memberService.changePassword(userDetails.getEmail(), request);
        return ResponseEntity.ok().build();
    }

    @DeleteMapping("/me")
    public ResponseEntity<Void> withdraw(
            @AuthenticationPrincipal CustomUserDetails userDetails) {
        memberService.withdraw(userDetails.getEmail());
        return ResponseEntity.noContent().build();
    }

    @GetMapping("/me/social")
    public ResponseEntity<List<SocialAccountResponse>> getSocialAccounts(
            @AuthenticationPrincipal CustomUserDetails userDetails) {
        return ResponseEntity.ok(memberService.getSocialAccounts(userDetails.getEmail()));
    }

    @DeleteMapping("/me/social/{provider}")
    public ResponseEntity<Void> unlinkSocialAccount(
            @AuthenticationPrincipal CustomUserDetails userDetails,
            @PathVariable String provider) {
        memberService.unlinkSocialAccount(userDetails.getEmail(), provider);
        return ResponseEntity.noContent().build();
    }
}
