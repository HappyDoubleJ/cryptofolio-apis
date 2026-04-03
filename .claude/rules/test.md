---
description: 테스트 코드를 작성하거나 수정할 때 적용
globs: "**/test/**/*.java"
---

# Test Convention

## 테스트 분류

| 종류 | 대상 | 어노테이션 | 특징 |
|------|------|-----------|------|
| Unit | Service, 엔티티 | 없음 (순수 JUnit) | Mock 사용. 빠름. |
| Slice | Controller | `@WebMvcTest` | MockMvc + Mock Service |
| Slice | Repository | `@DataJpaTest` | 실제 DB (H2 또는 Testcontainers) |
| Integration | 전체 | `@SpringBootTest` | 전체 컨텍스트 로드 |

## 네이밍

- 클래스: `{대상}Test` — `AuthServiceTest`, `MemberControllerTest`
- 메서드: `{메서드명}_{시나리오}_{기대결과}` 한국어 가능:
  ```java
  @Test
  void 이메일이_중복이면_DuplicateEmailException을_던진다() { ... }

  @Test
  void register_duplicateEmail_throwsDuplicateEmailException() { ... }
  ```

## 구조: Given-When-Then

```java
@Test
void login_validCredentials_returnsTokenResponse() {
    // given
    Member member = createMember("test@email.com", "encoded");
    when(memberRepository.findByEmailAndDeletedFalse("test@email.com"))
        .thenReturn(Optional.of(member));
    when(passwordEncoder.matches("raw", "encoded")).thenReturn(true);

    // when
    TokenResponse result = authService.login(new LoginRequest("test@email.com", "raw"));

    // then
    assertThat(result.accessToken()).isNotBlank();
    assertThat(result.refreshToken()).isNotBlank();
}
```

## Controller 테스트 (WebMvcTest)

```java
@WebMvcTest(AuthController.class)
class AuthControllerTest {
    @Autowired MockMvc mockMvc;
    @MockBean AuthService authService;

    @Test
    void register_validRequest_returns201() throws Exception {
        mockMvc.perform(post("/auth/register")
                .contentType(APPLICATION_JSON)
                .content(objectMapper.writeValueAsString(request)))
            .andExpect(status().isCreated())
            .andExpect(jsonPath("$.accessToken").exists());
    }
}
```

- Security 필터 포함: `@WithMockUser` 또는 직접 토큰 세팅.
- 인증이 필요한 엔드포인트는 SecurityConfig를 import하거나 `@AutoConfigureMockMvc(addFilters = false)`로 필터 비활성화.

## Security 테스트

- 인증 없이 보호된 API 호출 → 401 확인.
- 잘못된 토큰 → 401 확인.
- 만료된 토큰 → 401 + `TOKEN_EXPIRED` 확인.
- 권한 부족 → 403 확인.

## 금지 사항

- 프로덕션 코드에 테스트 전용 메서드를 추가하지 않는다.
- `Thread.sleep()`으로 비동기 테스트하지 않는다. `Awaitility` 등을 사용한다.
- 테스트 간 상태 공유(static 변수 등)를 하지 않는다.