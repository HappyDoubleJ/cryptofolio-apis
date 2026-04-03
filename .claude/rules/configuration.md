---
description: application.yml, 환경변수, 설정 클래스 관련 코드를 작성하거나 수정할 때 적용
globs: ["**/resources/application*.yml", "**/config/*Properties.java", "**/config/*Config.java"]
---

# Configuration Convention

## 프로필 전략

```
application.yml        → 모든 프로필에 공통. 시크릿은 ${ENV_VAR} 참조만.
application-local.yml  → 로컬 개발. docker-compose DB, 디버그 로깅, Swagger 활성화.
application-prod.yml   → 프로덕션. 환경변수 필수. Swagger 비활성화. validate ddl-auto.
```

## 환경변수 규칙

- **시크릿(비밀번호, API 키, JWT 키)은 절대 yml에 평문으로 넣지 않는다.**
- 공통 yml에서는 `${ENV_VAR}` 형태로만 참조한다. 폴백 기본값(`:default`)을 넣지 않는다.
- local yml에서만 개발용 기본값을 허용한다.
- prod에서 환경변수가 누락되면 애플리케이션이 기동에 실패해야 한다 (fail-fast).
- 새 환경변수를 추가하면 `.env.example`에도 반드시 추가한다.

## @ConfigurationProperties 패턴

설정값을 코드에서 사용할 때는 `@Value` 대신 `@ConfigurationProperties` 클래스를 만든다:

```java
@Getter @Setter
@Configuration
@ConfigurationProperties(prefix = "app.cors")
public class CorsProperties {
    private List<String> allowedOrigins = List.of();
}
```

- 타입 안전, IDE 자동완성, 테스트 용이.
- prefix 네이밍: `app.{도메인}` (예: `app.cors`, `app.oauth2`).

## 프로덕션 배포 (AWS/클라우드)

- 환경변수는 AWS SSM Parameter Store, Secrets Manager, ECS Task Definition, 또는 k8s Secret으로 주입.
- `SPRING_PROFILES_ACTIVE=prod`만 설정하면 나머지는 환경변수에서 자동 바인딩.
- DB 커넥션 풀(HikariCP)은 prod yml에서 환경변수로 튜닝 가능하게 열어둔다.
- Swagger/OpenAPI는 prod에서 비활성화한다.
- Actuator는 health, info만 노출. 내부 메트릭은 별도 모니터링 경로로.