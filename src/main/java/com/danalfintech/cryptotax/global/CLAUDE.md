# global 패키지

프로젝트 전반에 걸쳐 사용되는 공통 인프라 코드.
도메인 비즈니스 로직을 포함하지 않는다.

## 구조

```
global/
├── common/         # BaseTimeEntity 등 공통 엔티티/VO
├── config/         # SecurityConfig, JpaConfig, JwtConfig, CorsProperties, WebConfig
├── error/          # ErrorCode, BusinessException, GlobalExceptionHandler, ErrorResponse
├── security/       # JwtProvider, JwtAuthenticationFilter
└── util/           # (필요 시) 공통 유틸리티
```

## 설계 원칙

### config/
- 하나의 Config 클래스는 하나의 관심사만 담당한다 (SRP).
- `SecurityConfig`: HTTP 보안, CORS, 필터 체인. PasswordEncoder 빈 정의.
- `JwtConfig`: JWT 관련 프로퍼티 바인딩 (`@ConfigurationProperties(prefix = "jwt")`).
- `CorsProperties`: CORS 허용 출처를 yml에서 주입 (`@ConfigurationProperties(prefix = "app.cors")`).
- `JpaConfig`: `@EnableJpaAuditing`.
- `WebConfig`: 웹 MVC 설정 (인터셉터 등). CORS는 SecurityConfig에서 관리.

### error/
- `ErrorCode` enum에 모든 에러 코드를 중앙 관리한다.
- 코드 접두사: `C` (공통), `A` (인증), `M` (회원), `P` (포트폴리오), `T` (세금).
- 새 도메인 추가 시 ErrorCode에 해당 접두사로 에러 코드를 추가한다.
- `GlobalExceptionHandler`는 모든 예외를 `ErrorResponse`로 통일하여 반환한다.

### security/
- `JwtProvider`: 토큰 생성/검증. `@Value` 대신 `JwtConfig`로 프로퍼티 주입.
- `JwtAuthenticationFilter`: `OncePerRequestFilter`. Authorization 헤더에서 토큰 추출.
- Bearer 헤더 전용. 쿠키 인증 미사용.
- `shouldNotFilter()`로 `/auth/**`, `/oauth2/**` 경로 제외.

### common/
- `BaseTimeEntity`: `@MappedSuperclass` + `@EntityListeners(AuditingEntityListener)`.
- `createdAt` (생성 시 자동), `updatedAt` (수정 시 자동).
- 모든 엔티티가 상속한다.

## 의존 방향

다른 도메인 패키지(auth, member, portfolio 등)가 global을 의존한다.
global은 어떤 도메인 패키지도 의존하지 않는다. (단, SecurityConfig에서 JwtAuthenticationFilter를 주입받는 것은 예외)