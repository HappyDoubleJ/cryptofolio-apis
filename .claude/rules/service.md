---
description: Service 레이어 코드를 작성하거나 수정할 때 적용
globs: "**/service/**/*.java"
---

# Service Convention

## 역할

- 비즈니스 로직의 유일한 소유자. 트랜잭션 경계를 관리한다.
- 도메인 엔티티의 메서드를 호출하여 상태를 변경한다. 서비스에서 엔티티 필드를 직접 조작하지 않는다.
- 여러 도메인을 조율하는 흐름(orchestration)을 담당한다.

## 트랜잭션

```java
@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)  // 클래스 레벨: 읽기 전용 기본값
public class MemberService {

    @Transactional  // 쓰기 메서드만 오버라이드
    public void withdraw(Long memberId) { ... }
}
```

- 조회 메서드는 `@Transactional(readOnly = true)` — Hibernate flush 모드 MANUAL, DB 읽기 전용 커넥션 활용.
- 쓰기 메서드만 `@Transactional`으로 오버라이드한다.
- 서비스 간 호출 시 트랜잭션 전파를 반드시 고려한다. 기본은 `REQUIRED`.

## 예외 처리

- `BusinessException(ErrorCode)`를 던진다. 직접 HTTP 상태 코드를 다루지 않는다.
- 에러 메시지에 민감 정보(비밀번호, 토큰 등)를 포함하지 않는다.
- 계정 존재 여부를 노출하지 않는다: "이메일 또는 비밀번호가 올바르지 않습니다" (통일된 메시지).

## 의존성

- Repository, 다른 Service, 외부 클라이언트를 생성자 주입으로 받는다.
- Controller → Service → Repository 단방향 의존만 허용한다.
- Service → Service 호출은 허용하되, 순환 의존을 만들지 않는다.

## 네이밍

- 클래스: `{Domain}Service` (예: `AuthService`, `RefreshTokenService`)
- 메서드: 비즈니스 행위를 표현한다.
  - `register()`, `login()`, `refreshAccessToken()`, `withdraw()` (O)
  - `saveMember()`, `process()` (X — 너무 추상적)

## 로깅

- 비밀번호, 토큰 등 민감 정보를 로그에 절대 출력하지 않는다.
- 비즈니스 흐름의 주요 분기점에서 `log.info()` 또는 `log.warn()`으로 기록한다.