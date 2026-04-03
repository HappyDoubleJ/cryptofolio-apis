---
description: 인증/인가, JWT, OAuth2 관련 코드를 작성하거나 수정할 때 적용
globs: ["**/security/**/*.java", "**/auth/**/*.java", "**/config/SecurityConfig.java"]
---

# Security Convention

## JWT 설계

- **Access Token (30분)**: 서버에 저장하지 않음. 만료 전까지 유효.
- **Refresh Token (14일)**: UUID 기반. DB 저장. 삭제 시 즉시 무효화.
- Access Token의 subject는 `email`. claim에 `role` 포함.
- Refresh Token에는 사용자 정보를 넣지 않는다 (UUID만).
- 비밀키는 환경변수로 관리. 최소 256bit. 절대 하드코딩하지 않는다.

## SecurityConfig 필수 설정

```java
.sessionManagement(s -> s.sessionCreationPolicy(STATELESS))  // 세션 없음
.csrf(csrf -> csrf.disable())                                 // JWT+Header → CSRF 불필요
.cors(cors -> cors.configurationSource(...))                  // 명시적 출처만 허용
```

## 인증 필터 (JwtAuthenticationFilter)

- `OncePerRequestFilter` 상속.
- Authorization: Bearer 헤더에서 토큰 추출.
- `ExpiredJwtException` → 401 + `TOKEN_EXPIRED` (클라이언트가 refresh 호출).
- `JwtException` → 401 + `INVALID_TOKEN` (재로그인 필요).
- `shouldNotFilter()`로 인증 불필요 경로 제외 (`/auth/**`, `/oauth2/**`).

## OAuth2 소셜 로그인

- `DefaultOAuth2UserService`를 상속한 `CustomOAuth2UserService`에서 회원 처리.
- 프로바이더별 응답 형식은 `OAuthUserInfo` 인터페이스 + Factory 패턴으로 통일.
- 프로바이더 추가 시: enum 값 추가 → UserInfo 구현 → Factory case 추가 → yml 설정. 기존 코드 수정 없음 (OCP).
- 소셜 로그인 성공 후 자체 JWT를 발급하여 클라이언트에 전달한다.

## 에러 응답 보안

- 계정 열거 공격 방지: "이메일 또는 비밀번호가 올바르지 않습니다" (통일된 메시지).
- 스택 트레이스를 클라이언트에 노출하지 않는다.
- 비밀번호를 로그에 출력하지 않는다.

## CORS

- `allowedOrigins`에 와일드카드(`*`)를 사용하지 않는다.
- `allowCredentials`는 JWT+Header 방식이므로 `false` (프로덕션).
- `allowedHeaders`에 `Authorization`, `Content-Type`만 명시한다.

## 비밀번호

- `PasswordEncoder` (BCrypt) 사용. 직접 해시하지 않는다.
- 비밀번호 변경 시 현재 비밀번호 확인 필수.
- 비밀번호 변경 후 모든 Refresh Token 삭제 (전 기기 로그아웃).