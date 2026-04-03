---
description: 예외 처리, ErrorCode, BusinessException 관련 코드를 작성하거나 수정할 때 적용
globs: ["**/error/**/*.java", "**/exception/**/*.java"]
---

# Error Handling Convention

## 구조

```
BusinessException(ErrorCode) → GlobalExceptionHandler → ErrorResponse(JSON)
```

- 모든 비즈니스 예외는 `BusinessException`을 상속하거나 직접 사용한다.
- HTTP 상태 코드는 `ErrorCode` enum에 정의한다. 서비스에서 직접 상태 코드를 다루지 않는다.

## ErrorCode 추가 규칙

```java
// 접두사로 도메인 구분
// C: 공통, A: 인증, M: 회원, P: 포트폴리오, T: 세금
DUPLICATE_EMAIL(HttpStatus.CONFLICT, "M001", "이미 사용 중인 이메일입니다."),
MEMBER_NOT_FOUND(HttpStatus.NOT_FOUND, "M002", "회원을 찾을 수 없습니다."),
INVALID_REFRESH_TOKEN(HttpStatus.UNAUTHORIZED, "A003", "유효하지 않은 Refresh Token입니다."),
```

- 코드 접두사로 도메인을 구분한다.
- 메시지는 사용자 친화적 한국어로 작성한다.
- 보안상 민감한 정보를 메시지에 포함하지 않는다.

## GlobalExceptionHandler

- `BusinessException` → ErrorCode의 상태 코드 + 메시지 반환.
- `MethodArgumentNotValidException` → 400 + 필드별 에러 목록.
- `Exception` (catch-all) → 500 + 일반 메시지. 스택 트레이스는 로그에만.
- 새로운 예외 타입을 추가할 때는 GlobalExceptionHandler에 핸들러도 추가한다.