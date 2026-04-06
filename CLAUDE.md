# CryptoFolio APIs

암호화폐 포트폴리오 관리 + 세금 시뮬레이션 + LLM 기반 설명 서비스의 백엔드 API.

## Tech Stack

- Java 21, Spring Boot 3.4.x, Spring Security 6.x
- Spring Data JPA + PostgreSQL 16
- jjwt 0.12.x (io.jsonwebtoken)
- Lombok, Springdoc OpenAPI
- Gradle Kotlin DSL
- 클라이언트: React Native (모바일 앱)
- 배포: AWS (또는 클라우드) 예정

## Architecture

도메인 기반 패키지 구조. 각 도메인은 독립적인 모듈로 관리한다.

```
com.danalfintech.cryptotax/
├── global/          # 공통 인프라 (config, security, error, common)
├── auth/            # 인증 (JWT, OAuth2 카카오 로그인)
├── member/          # 회원 (엔티티, 프로필 관리, 소셜 연동)
├── portfolio/       # 포트폴리오 관리
├── tax/             # 세금 시뮬레이션
└── explanation/     # LLM 기반 설명
```

## Layer Convention

각 도메인 패키지 내부는 아래 레이어로 구성한다:

```
{domain}/
├── controller/   # HTTP 엔드포인트 (입력 검증, 응답 변환)
├── service/      # 비즈니스 로직 (트랜잭션 경계)
├── domain/       # 엔티티, VO, Enum (또는 entity/)
├── repository/   # Spring Data JPA Repository
└── dto/          # 요청/응답 DTO (record 사용)
```

## Key Design Decisions

- **카카오 OAuth2 로그인 전용**: 자체 회원가입/로그인 없음. 카카오 소셜 로그인만 지원. Google/Naver는 코드 스텁으로 확장 준비.
- **Stateless JWT 인증**: 세션 없음. Authorization: Bearer 헤더 사용.
- **Access Token(30분) + Refresh Token(14일)**: Refresh Token은 DB 저장.
- **CSRF 비활성화**: JWT + Header 전송이므로 CSRF 불필요.
- **논리 삭제**: Member는 deleted 플래그 + 개인정보 마스킹 후 30일 뒤 물리 삭제.
- **ErrorCode enum 기반 예외 처리**: BusinessException + GlobalExceptionHandler.

## General Conventions

- DTO는 Java `record`로 선언한다. 클래스로 만들지 않는다.
- 엔티티에 비즈니스 메서드를 둔다 (Rich Domain Model). 서비스는 흐름 조율만 한다.
- `@Transactional(readOnly = true)`를 서비스 클래스에 기본 적용하고, 쓰기 메서드만 `@Transactional` 오버라이드.
- Lombok: `@Getter`, `@NoArgsConstructor(access = PROTECTED)`, `@Builder`, `@RequiredArgsConstructor` 사용. `@Setter`는 엔티티에 사용 금지 (연관관계 편의 메서드 제외).
- 생성자 주입만 사용한다. `@Autowired` 필드/세터 주입 금지.
- `Optional`은 반환 타입에만 사용한다. 파라미터나 필드에 쓰지 않는다.
- 매직 넘버 금지. 상수로 추출하거나 설정값으로 관리한다.

## Configuration Strategy

프로필 기반 설정 분리. 모든 시크릿은 환경변수로 관리한다.

```
application.yml        # 공통 설정 (프로필 무관)
application-local.yml  # 로컬 개발 (docker-compose DB, 디버그 로깅)
application-prod.yml   # 프로덕션 (환경변수에서 DB/시크릿 주입, Swagger 비활성화)
```

- **시크릿은 절대 yml에 평문으로 넣지 않는다.** `${ENV_VAR}` 참조만 사용.
- local 프로필만 폴백 기본값(`:default`) 허용. prod는 환경변수 누락 시 기동 실패해야 한다.
- CORS 허용 출처는 `app.cors.allowed-origins`로 외부화. 코드에 하드코딩하지 않는다.
- `.env.example`에 모든 환경변수를 문서화. `.env`는 gitignore 대상.

## Build & Run

```bash
# 환경변수 설정
cp .env.example .env    # 값을 채워 넣는다

# 로컬 DB 실행
docker-compose up -d

# 애플리케이션 실행
./gradlew bootRun

# 테스트
./gradlew test

# Swagger UI (로컬만)
open http://localhost:8080/swagger-ui.html
```

## Environment Variables

`.env.example` 참조. 주요 변수:

| 변수 | 용도 | local 기본값 |
|------|------|-------------|
| `SPRING_PROFILES_ACTIVE` | 활성 프로필 | `local` |
| `JWT_SECRET` | JWT 서명 키 (최소 256bit) | 개발용 고정값 |
| `DB_HOST` / `DB_PORT` / `DB_NAME` | DB 접속 정보 | localhost:5433/cryptofolio |
| `DB_USERNAME` / `DB_PASSWORD` | DB 인증 | dev/dev1234 |
| `KAKAO_CLIENT_ID` / `KAKAO_CLIENT_SECRET` | 카카오 OAuth2 | - |
| `OAUTH2_REDIRECT_URI` | 소셜 로그인 리다이렉트 | cryptofolio://oauth/callback |
| `CORS_ALLOWED_ORIGINS` | CORS 허용 출처 (쉼표 구분) | localhost:3000,5173 |
