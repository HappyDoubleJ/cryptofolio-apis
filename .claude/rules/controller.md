---
description: Controller 레이어 코드를 작성하거나 수정할 때 적용
globs: "**/controller/**/*.java"
---

# Controller Convention

## 역할

- HTTP 요청 수신, 입력 검증, 서비스 호출, 응답 변환만 수행한다.
- 비즈니스 로직을 포함하지 않는다. if문으로 분기하고 있다면 서비스로 이동시킨다.
- 하나의 Controller는 하나의 Service만 주입받는 것을 원칙으로 한다.

## 네이밍

- 클래스: `{Domain}Controller` (예: `AuthController`, `MemberController`)
- 메서드: HTTP 동사가 아닌 비즈니스 의미를 담는다.
  - `register()`, `login()`, `getMyProfile()` (O)
  - `postMember()`, `getMember()` (X)

## 어노테이션

```java
@RestController
@RequestMapping("/api/members")  // 복수형 명사. 동사 금지.
@RequiredArgsConstructor
```

## 요청/응답

- 요청 DTO에 `@Valid` 붙여서 검증한다. 검증 로직을 컨트롤러에 직접 쓰지 않는다.
- 응답은 `ResponseEntity<T>`를 반환한다. 상태 코드를 명시적으로 지정한다.
- 생성(201), 삭제(204 No Content), 조회(200), 수정(200) 상태 코드를 정확히 사용한다.

## 현재 사용자 식별

- `@AuthenticationPrincipal`로 현재 사용자를 꺼낸다.
- URL에 사용자 ID를 노출하지 않는다. `/members/me` 패턴을 사용한다.
- IDOR(Insecure Direct Object Reference) 방지: 항상 인증된 사용자 기준으로 조회한다.

## 예시

```java
@PostMapping("/register")
public ResponseEntity<TokenResponse> register(@Valid @RequestBody RegisterRequest request) {
    TokenResponse response = authService.register(request);
    return ResponseEntity.status(HttpStatus.CREATED).body(response);
}
```