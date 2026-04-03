package com.danalfintech.cryptotax.member.controller;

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
    public ResponseEntity<MemberProfileResponse> getMyProfile(@AuthenticationPrincipal String email) {
        return ResponseEntity.ok(memberService.getMyProfile(email));
    }

    @PutMapping("/me")
    public ResponseEntity<Void> updateNickname(@AuthenticationPrincipal String email,
                                                @Valid @RequestBody UpdateNicknameRequest request) {
        memberService.updateNickname(email, request);
        return ResponseEntity.ok().build();
    }

    @PutMapping("/me/password")
    public ResponseEntity<Void> changePassword(@AuthenticationPrincipal String email,
                                                @Valid @RequestBody ChangePasswordRequest request) {
        memberService.changePassword(email, request);
        return ResponseEntity.ok().build();
    }

    @DeleteMapping("/me")
    public ResponseEntity<Void> withdraw(@AuthenticationPrincipal String email) {
        memberService.withdraw(email);
        return ResponseEntity.noContent().build();
    }

    @GetMapping("/me/social")
    public ResponseEntity<List<SocialAccountResponse>> getSocialAccounts(
            @AuthenticationPrincipal String email) {
        return ResponseEntity.ok(memberService.getSocialAccounts(email));
    }

    @DeleteMapping("/me/social/{provider}")
    public ResponseEntity<Void> unlinkSocialAccount(@AuthenticationPrincipal String email,
                                                     @PathVariable String provider) {
        memberService.unlinkSocialAccount(email, provider);
        return ResponseEntity.noContent().build();
    }
}
