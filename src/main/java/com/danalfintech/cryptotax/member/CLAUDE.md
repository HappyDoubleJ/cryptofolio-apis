# member 패키지

회원 엔티티, 프로필 관리, 소셜 계정 연동/해제, 회원 탈퇴.

## 구조

```
member/
├── entity/
│   ├── Member.java              # 회원 엔티티 (핵심 도메인)
│   ├── SocialAccount.java       # 소셜 계정 엔티티 (1:N with Member)
│   ├── RefreshToken.java        # Refresh Token 엔티티
│   ├── Role.java                # USER, ADMIN enum
│   └── SocialProvider.java      # KAKAO, GOOGLE, NAVER enum
├── repository/
│   ├── MemberRepository.java
│   ├── SocialAccountRepository.java
│   └── RefreshTokenRepository.java
├── controller/
│   └── MemberController.java    # /api/members/** 엔드포인트
├── service/
│   └── MemberService.java       # 프로필 조회/수정, 탈퇴, 소셜 연동 해제
└── dto/
    ├── MemberProfileResponse.java
    ├── UpdateNicknameRequest.java
    ├── ChangePasswordRequest.java
    └── SocialAccountResponse.java
```

## API 엔드포인트

| Method | Path | 설명 | 인증 |
|--------|------|------|------|
| GET | `/api/members/me` | 내 프로필 조회 | 필요 |
| PUT | `/api/members/me` | 닉네임 수정 | 필요 |
| PUT | `/api/members/me/password` | 비밀번호 변경 | 필요 |
| DELETE | `/api/members/me` | 회원 탈퇴 | 필요 |
| GET | `/api/members/me/social` | 소셜 계정 목록 | 필요 |
| DELETE | `/api/members/me/social/{provider}` | 소셜 연동 해제 | 필요 |

## ERD

```
Member (1) ──── (N) SocialAccount
Member (1) ──── (N) RefreshToken
```

## Member 엔티티 설계

- `email`: UNIQUE. 로그인 식별자.
- `password`: nullable. 소셜 전용 회원은 null. 자체 가입만 BCrypt 해시.
- `role`: USER | ADMIN. EnumType.STRING.
- `deleted` + `deletedAt`: 논리 삭제. 탈퇴 시 개인정보 마스킹.
- 비즈니스 메서드: `updatePassword()`, `updateNickname()`, `withdraw()`, `addSocialAccount()`, `hasPassword()`.

## SocialAccount 엔티티 설계

- `provider` + `providerId`로 유니크 제약.
- Member와 N:1 관계. LAZY fetch.
- 프로바이더 추가 시 SocialProvider enum에 값만 추가.

## RefreshToken 엔티티 설계

- `token`: UUID 문자열. UNIQUE.
- `expiryDate`: 만료 시각.
- `isExpired()`: 만료 여부 확인 메서드.
- BaseTimeEntity 미상속 가능 (updatedAt 불필요).

## 핵심 비즈니스 로직

### 비밀번호 변경 (MemberService)
1. 현재 비밀번호 확인 (PasswordEncoder.matches)
2. 새 비밀번호 강도 검증
3. 이전 비밀번호와 동일 여부 확인
4. BCrypt 해싱 후 저장
5. 모든 Refresh Token 삭제 → 전 기기 로그아웃

### 회원 탈퇴 (MemberService)
1. Refresh Token 전부 삭제
2. 소셜 연동 전부 해제
3. `member.withdraw()` 호출:
   - email → `withdrawn_{id}@deleted.com`
   - nickname → "탈퇴한 사용자"
   - password → null
   - deleted=true, deletedAt=now()
4. (스케줄러) 30일 후 물리 삭제

### 소셜 계정 연동 해제 (MemberService)
1. 현재 소셜 계정 수 확인
2. 비밀번호 존재 여부 확인
3. 소셜 1개 + 비밀번호 없음 → CannotUnlinkException ("최소 1개의 로그인 수단 필요")
4. 그 외 → 해당 소셜 계정 삭제

## Repository 쿼리 패턴

- `MemberRepository`: 모든 조회에 `AndDeletedFalse` 조건 포함.
- `SocialAccountRepository`: `findByProviderAndProviderId()` — 소셜 로그인 시 기존 연동 확인.
- `RefreshTokenRepository`: `findByToken()`, `deleteAllByMember()` — 로그아웃, 비밀번호 변경 시.