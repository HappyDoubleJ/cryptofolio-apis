package com.danalfintech.cryptotax.global.error;

import lombok.Getter;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;

@Getter
@RequiredArgsConstructor
public enum ErrorCode {

    // 공통 (C)
    INTERNAL_SERVER_ERROR(HttpStatus.INTERNAL_SERVER_ERROR, "C001", "서버 내부 오류가 발생했습니다."),
    INVALID_INPUT_VALUE(HttpStatus.BAD_REQUEST, "C002", "잘못된 입력값입니다."),
    UNAUTHORIZED(HttpStatus.UNAUTHORIZED, "C003", "인증이 필요합니다."),
    FORBIDDEN(HttpStatus.FORBIDDEN, "C004", "접근 권한이 없습니다."),
    RESOURCE_NOT_FOUND(HttpStatus.NOT_FOUND, "C005", "요청한 리소스를 찾을 수 없습니다."),

    // 인증 (A)
    INVALID_TOKEN(HttpStatus.UNAUTHORIZED, "A001", "유효하지 않은 토큰입니다."),
    EXPIRED_TOKEN(HttpStatus.UNAUTHORIZED, "A002", "만료된 토큰입니다."),
    INVALID_REFRESH_TOKEN(HttpStatus.UNAUTHORIZED, "A003", "유효하지 않은 Refresh Token입니다."),
    EXPIRED_REFRESH_TOKEN(HttpStatus.UNAUTHORIZED, "A004", "만료된 Refresh Token입니다. 다시 로그인해주세요."),
    LOGIN_FAILED(HttpStatus.UNAUTHORIZED, "A005", "이메일 또는 비밀번호가 올바르지 않습니다."),
    SOCIAL_LOGIN_ONLY(HttpStatus.BAD_REQUEST, "A006", "소셜 로그인으로 가입된 계정입니다."),

    // 회원 (M)
    DUPLICATE_EMAIL(HttpStatus.CONFLICT, "M001", "이미 사용 중인 이메일입니다."),
    MEMBER_NOT_FOUND(HttpStatus.NOT_FOUND, "M002", "회원을 찾을 수 없습니다."),
    CANNOT_UNLINK_SOCIAL(HttpStatus.BAD_REQUEST, "M003", "최소 1개의 로그인 수단이 필요합니다."),
    SAME_PASSWORD(HttpStatus.BAD_REQUEST, "M004", "현재 비밀번호와 동일한 비밀번호입니다."),
    PASSWORD_MISMATCH(HttpStatus.BAD_REQUEST, "M005", "현재 비밀번호가 올바르지 않습니다."),

    // 수집 (COL)
    COLLECTION_ALREADY_IN_PROGRESS(HttpStatus.CONFLICT, "COL001", "이미 진행 중인 수집 작업이 있습니다."),
    COLLECTION_JOB_NOT_FOUND(HttpStatus.NOT_FOUND, "COL002", "수집 작업을 찾을 수 없습니다."),
    COLLECTION_SERVICE_UNAVAILABLE(HttpStatus.SERVICE_UNAVAILABLE, "COL003", "수집 기능이 일시 중단되었습니다."),

    // 거래소 (EX)
    EXCHANGE_API_KEY_NOT_FOUND(HttpStatus.NOT_FOUND, "EX001", "거래소 API 키를 찾을 수 없습니다."),
    EXCHANGE_API_KEY_INVALID(HttpStatus.BAD_REQUEST, "EX002", "유효하지 않은 거래소 API 키입니다.");

    private final HttpStatus status;
    private final String code;
    private final String message;
}
