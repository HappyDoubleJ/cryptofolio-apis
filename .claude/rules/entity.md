---
description: JPA 엔티티 코드를 작성하거나 수정할 때 적용
globs: ["**/domain/**/*.java", "**/entity/**/*.java"]
---

# Entity Convention

## 기본 구조

```java
@Entity
@Table(name = "member")
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)  // JPA 프록시용. public 금지.
@Builder
@AllArgsConstructor
public class Member extends BaseTimeEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    // ...
}
```

## 핵심 원칙: Rich Domain Model

- 엔티티는 자신의 상태를 스스로 변경하는 비즈니스 메서드를 갖는다.
- Setter 대신 의미 있는 메서드명을 사용한다:
  - `updatePassword(encoded)` (O) / `setPassword(encoded)` (X)
  - `withdraw()` (O) / `setDeleted(true)` (X)
- 불변식(invariant)을 엔티티 내부에서 검증한다.

## @Setter 금지

- 엔티티에 `@Setter`를 사용하지 않는다.
- 유일한 예외: 양방향 연관관계 편의 메서드에서 `@Setter`를 사용하는 경우 (예: `SocialAccount.setMember()`).
- 외부에서 필드를 직접 변경하는 것을 차단하여 도메인 무결성을 보장한다.

## 연관관계

- 다대일(`@ManyToOne`)은 항상 `FetchType.LAZY`를 명시한다. EAGER는 N+1 문제의 원인.
- 일대다(`@OneToMany`)는 필요할 때만 선언한다. 양방향 매핑의 주인(owning side)은 FK가 있는 쪽.
- 연관관계 편의 메서드를 양쪽에 만든다:
  ```java
  public void addSocialAccount(SocialAccount sa) {
      this.socialAccounts.add(sa);
      sa.setMember(this);
  }
  ```

## ID 전략

- `GenerationType.IDENTITY` 사용 (PostgreSQL BIGSERIAL).
- 복합키보다 단일 대리키를 선호한다.

## Enum 매핑

- `@Enumerated(EnumType.STRING)` — ORDINAL은 순서 변경 시 데이터 깨짐.

## 논리 삭제 패턴

```java
@Builder.Default
private boolean deleted = false;
private LocalDateTime deletedAt;

public void withdraw() {
    this.deleted = true;
    this.deletedAt = LocalDateTime.now();
    // 개인정보 마스킹 로직
}
```

## BaseTimeEntity 상속

- 모든 엔티티는 `BaseTimeEntity`를 상속하여 `createdAt`, `updatedAt`을 자동 관리한다.
- 단, 생명주기가 짧은 엔티티(RefreshToken 등)는 `updatedAt`이 불필요하면 직접 `createdAt`만 선언해도 된다.