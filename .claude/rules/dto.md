---
description: DTO(요청/응답) 코드를 작성하거나 수정할 때 적용
globs: "**/dto/**/*.java"
---

# DTO Convention

## Java Record 사용

```java
public record RegisterRequest(
    @NotBlank @Email String email,
    @NotBlank @Size(min = 8, max = 20) String password,
    @NotBlank @Size(min = 2, max = 20) String nickname
) {}
```

- 모든 DTO는 `record`로 선언한다. class로 만들지 않는다.
- record는 불변이며, `equals()`, `hashCode()`, `toString()`을 자동 생성한다.
- Lombok 어노테이션 불필요 (`@Getter`, `@AllArgsConstructor` 등).

## 네이밍

- 요청: `{Action}Request` — `RegisterRequest`, `LoginRequest`, `ChangePasswordRequest`
- 응답: `{Domain}Response` 또는 `{Action}Response` — `TokenResponse`, `MemberProfileResponse`
- 내부 전달용 DTO가 필요하면 `{Domain}Info` 또는 `{Domain}Command`

## 검증 (Validation)

- 요청 DTO 필드에 Bean Validation 어노테이션을 적용한다.
- `@NotBlank`, `@Email`, `@Size`, `@Min`, `@Max`, `@Pattern` 등.
- 복합 검증이 필요하면 커스텀 Validator를 만든다.
- 응답 DTO에는 검증 어노테이션을 붙이지 않는다.

## 변환

- 엔티티 → 응답 DTO 변환은 DTO 내부의 정적 팩토리 메서드로 수행한다:
  ```java
  public record MemberProfileResponse(String email, String nickname) {
      public static MemberProfileResponse from(Member member) {
          return new MemberProfileResponse(member.getEmail(), member.getNickname());
      }
  }
  ```
- 요청 DTO → 엔티티 변환은 Service 또는 엔티티의 팩토리 메서드에서 수행한다.

## 보안

- 응답 DTO에 비밀번호, 토큰 해시, 내부 ID 등 민감 정보를 포함하지 않는다.
- `password` 필드가 있는 요청 DTO의 `toString()`이 비밀번호를 노출하지 않도록 주의한다 (record의 기본 toString은 모든 필드를 노출하므로, 로그 출력 시 주의).