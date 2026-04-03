# auth 패키지

자체 회원가입/로그인 + OAuth2 소셜 로그인 + JWT 토큰 관리.

## 구조

```
auth/
├── controller/
│   └── AuthController.java          # /auth/** 엔드포인트
├── service/
│   ├── AuthService.java             # 회원가입, 로그인 비즈니스 로직
│   └── RefreshTokenService.java     # Refresh Token CRUD, 토큰 갱신
├── dto/
│   ├── RegisterRequest.java         # 회원가입 요청
│   ├── LoginRequest.java            # 로그인 요청
│   ├── RefreshRequest.java          # 토큰 갱신 요청
│   └── TokenResponse.java           # 토큰 응답 (로그인/갱신 공통)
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
| POST | `/auth/register` | 자체 회원가입 | 불필요 |
| POST | `/auth/login` | 자체 로그인 → JWT 발급 | 불필요 |
| POST | `/auth/refresh` | Access Token 갱신 | 불필요 |
| POST | `/auth/logout` | 로그아웃 (Refresh Token 삭제) | 불필요 |

## 핵심 비즈니스 로직

### 회원가입 (AuthService.register)
1. 이메일 중복 체크 (`existsByEmailAndDeletedFalse`)
2. 비밀번호 BCrypt 해싱
3. Member 생성 (role=USER, password=해시)
4. Access + Refresh Token 발급
5. Refresh Token DB 저장
6. TokenResponse 반환

### 로그인 (AuthService.login)
1. 이메일로 Member 조회 → 없으면 "이메일 또는 비밀번호가 올바르지 않습니다" (계정 열거 방지)
2. password가 null → "소셜 로그인으로 가입된 계정입니다"
3. PasswordEncoder.matches() → 불일치 시 동일한 에러 메시지
4. 토큰 발급 → TokenResponse 반환

### 토큰 갱신 (RefreshTokenService.refreshAccessToken)
1. DB에서 Refresh Token 조회 → 없으면 401
2. 만료 확인 → 만료 시 DB 삭제 + 401
3. 새 Access Token 발급
4. (선택) Refresh Token Rotation

### 로그아웃 (RefreshTokenService.logout)
1. Refresh Token을 DB에서 삭제
2. Access Token은 서버에서 무효화 불가 → 클라이언트가 삭제

## OAuth2 소셜 로그인 흐름

Spring Security가 1~6단계 자동 처리. 우리가 구현하는 것:

### CustomOAuth2UserService.loadUser() — 3가지 시나리오
1. **이미 연결된 소셜 계정** → 기존 회원으로 로그인
2. **같은 이메일로 가입된 회원 존재** → 소셜 계정 자동 연동
3. **완전 신규 사용자** → 회원가입 + 소셜 연동 (password=null)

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
5. 기존 코드 수정 없음 (OCP)

## 보안 주의사항

- 로그인 실패 시 "이메일 또는 비밀번호가 올바르지 않습니다" — 계정 존재 여부 노출 금지
- 비밀번호를 로그에 출력하지 않는다
- Refresh Token은 UUID 기반 — JWT가 아닌 opaque token
- JWT 비밀키는 환경변수로 관리. 코드에 하드코딩 금지