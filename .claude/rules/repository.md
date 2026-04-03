---
description: Repository 인터페이스를 작성하거나 수정할 때 적용
globs: "**/repository/**/*.java"
---

# Repository Convention

## 기본 구조

```java
public interface MemberRepository extends JpaRepository<Member, Long> {
    // 쿼리 메서드만 선언. 구현 코드 없음.
}
```

## 네이밍

- 인터페이스: `{Entity}Repository`
- 메서드: Spring Data 쿼리 메서드 네이밍 규칙을 따른다.
  - `findByEmailAndDeletedFalse(String email)` — 조건을 메서드명에 명시
  - `existsByEmailAndDeletedFalse(String email)` — 존재 여부 확인
  - `deleteByToken(String token)` — 삭제

## 논리 삭제 필터링

- `deleted` 필드가 있는 엔티티의 조회 메서드에는 반드시 `AndDeletedFalse`를 포함한다.
- 물리 삭제된 데이터가 조회되지 않도록 한다.

## 성능

- 단순 존재 여부 확인은 `existsBy...`를 사용한다 (`findBy...` 후 null 체크보다 효율적).
- 대량 삭제는 `@Modifying @Query`로 벌크 연산을 사용한다 (영속성 컨텍스트 미동기화 주의).
- N+1 방지가 필요한 조회는 `@EntityGraph` 또는 `JOIN FETCH` JPQL을 사용한다.

## 커스텀 쿼리

- Spring Data 메서드명으로 표현이 어려우면 `@Query` JPQL을 사용한다.
- 네이티브 쿼리는 최후의 수단. JPA가 지원하지 않는 DB 기능이 필요할 때만.
- 동적 쿼리가 필요하면 QueryDSL 또는 Specification을 고려한다.

## 금지 사항

- Repository에 비즈니스 로직을 넣지 않는다. 기본 CRUD + 조건부 조회만.
- `@Repository` 어노테이션은 생략한다. `JpaRepository` 상속만으로 충분.