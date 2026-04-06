# auth 패키지

OAuth2 소셜 로그인 + JWT 토큰 관리.

## 구조

```
auth/
├── controller/
│   └── AuthController.java          # /auth/** 엔드포인트
├── service/
│   └── RefreshTokenService.java     # Refresh Token CRUD, 토큰 갱신
├── dto/
│   ├── RefreshRequest.java          # 토큰 갱신/로그아웃 요청
│   └── TokenResponse.java           # 토큰 응답
└── oauth2/
    ├── CustomOAuth2UserService.java  # 소셜 로그인 회원 처리 (핵심 로직)
    ├── CustomOAuth2User.java         # Spring Security OAuth2User 래퍼
    ├── OAuth2SuccessHandler.java     # 소셜 로그인 성공 → 자체 JWT 발급
    ├── OAuth2FailureHandler.java     # 소셜 로그인 실패 처리
    └── userinfo/
        ├── OAuthUserInfo.java        # 프로바이더 응답 추상화 인터페이스
        ├── KakaoUserInfo.java        # 카카오 응답 파싱 (중첩 구조)
        ├── GoogleUserInfo.java       # Google 응답 파싱 (플랫 구조)
        ├── NaverUserInfo.java        # 네이버 응답 파싱 (response 래핑)
        └── OAuthUserInfoFactory.java # Factory 패턴 — provider별 구현체 생성
```

## API 엔드포인트

| Method | Path | 설명 | 인증 |
|--------|------|------|------|
| POST | `/auth/refresh` | Access Token 갱신 | 불필요 |
| POST | `/auth/logout` | 로그아웃 (Refresh Token 삭제) | 불필요 |

## 핵심 비즈니스 로직

### 토큰 갱신 (RefreshTokenService.refreshAccessToken)
1. DB에서 Refresh Token 조회 → 없으면 401
2. 만료 확인 → 만료 시 DB 삭제 + 401
3. 새 Access Token 발급
4. 기존 Refresh Token 유지

### 로그아웃 (RefreshTokenService.logout)
1. Refresh Token을 DB에서 삭제
2. Access Token은 서버에서 무효화 불가 → 클라이언트가 삭제

## OAuth2 소셜 로그인 흐름

현재 활성화된 프로바이더는 카카오다.

### CustomOAuth2UserService.loadUser() — 3가지 시나리오
1. **이미 연결된 소셜 계정** → 기존 회원으로 로그인
2. **동일 이메일 회원 존재 + 소셜 계정 없음** → 해당 회원에 카카오 계정 연결
3. **동일 이메일 회원 존재 + 다른 소셜 계정 있음** → 로그인 거부 ("기존 로그인 수단으로 이용해주세요")
4. **완전 신규 사용자** → 회원 생성 + 카카오 계정 연결
5. 카카오 이메일이 없으면 로그인 실패

TODO:
- Google/Naver를 활성화할 때는 이메일 기준 자동 병합 대신 명시적 계정 연동 정책을 다시 정한다.

### OAuth2SuccessHandler — JWT 발급
- CustomOAuth2User에서 Member 꺼내기
- 자체 Access + Refresh Token 발급
- 딥링크 URL로 리다이렉트 (`cryptofolio://oauth/callback?accessToken=...&refreshToken=...`)

## OAuthUserInfo — 프로바이더 추상화 (Strategy + Factory 패턴)

각 프로바이더의 JSON 응답 형식이 다르므로 인터페이스로 통일:
- `getProviderId()`: 프로바이더가 부여한 고유 ID
- `getEmail()`: 사용자 이메일
- `getNickname()`: 사용자 닉네임

프로바이더 추가 시 해야 할 일:
1. `SocialProvider` enum에 값 추가
2. `OAuthUserInfo` 구현 클래스 추가
3. `OAuthUserInfoFactory` switch case 추가
4. `application.yml` registration + provider 설정
5. 계정 연동 정책 재검토

## 보안 주의사항

- Refresh Token은 UUID 기반 — JWT가 아닌 opaque token
- JWT 비밀키는 환경변수로 관리. 코드에 하드코딩 금지
- 카카오 이메일은 필수 식별 정보로 사용한다
