#!/usr/bin/env python3
"""CryptoFolio 인증 시스템 기술 문서 생성기"""

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import os

doc = Document()

# ─── 스타일 설정 ───
style = doc.styles['Normal']
font = style.font
font.name = 'Malgun Gothic'
font.size = Pt(10.5)
style.element.rPr.rFonts.set(qn('w:eastAsia'), 'Malgun Gothic')

for i in range(1, 5):
    heading_style = doc.styles[f'Heading {i}']
    heading_style.font.name = 'Malgun Gothic'
    heading_style.element.rPr.rFonts.set(qn('w:eastAsia'), 'Malgun Gothic')
    heading_style.font.color.rgb = RGBColor(0x1a, 0x1a, 0x2e)

# ─── 헬퍼 함수 ───
def add_colored_heading(text, level=1, color=None):
    h = doc.add_heading(text, level=level)
    if color:
        for run in h.runs:
            run.font.color.rgb = color
    return h

def add_box(text, bg_color='E8F4FD', border_color='2196F3', font_color='1a1a2e'):
    """컬러 박스 (정보 강조용)"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    pPr = p._element.get_or_add_pPr()
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_color}" w:val="clear"/>')
    pPr.append(shading)
    # 테두리
    borders = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:left w:val="single" w:sz="12" w:space="8" w:color="{border_color}"/>'
        f'</w:pBdr>'
    )
    pPr.append(borders)
    run = p.add_run(text)
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(int(font_color[:2],16), int(font_color[2:4],16), int(font_color[4:],16))
    return p

def add_warning_box(text):
    return add_box(text, bg_color='FFF3E0', border_color='FF9800', font_color='E65100')

def add_success_box(text):
    return add_box(text, bg_color='E8F5E9', border_color='4CAF50', font_color='1B5E20')

def add_code_block(text, language='java'):
    """코드 블록 스타일"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    pPr = p._element.get_or_add_pPr()
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F5F5F5" w:val="clear"/>')
    pPr.append(shading)
    borders = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="4" w:space="4" w:color="CCCCCC"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="4" w:color="CCCCCC"/>'
        f'  <w:left w:val="single" w:sz="4" w:space="8" w:color="CCCCCC"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="8" w:color="CCCCCC"/>'
        f'</w:pBdr>'
    )
    pPr.append(borders)
    run = p.add_run(text)
    run.font.name = 'Consolas'
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    return p

def add_table_with_style(headers, rows, col_widths=None):
    """스타일 테이블"""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # 헤더
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="2196F3" w:val="clear"/>')
        cell._element.get_or_add_tcPr().append(shading)
        for run in cell.paragraphs[0].runs:
            run.font.bold = True
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            run.font.size = Pt(10)

    # 데이터 행
    for i, row in enumerate(rows):
        bg = 'FFFFFF' if i % 2 == 0 else 'F5F5F5'
        for j, val in enumerate(row):
            cell = table.rows[i+1].cells[j]
            cell.text = str(val)
            cell.paragraphs[0].runs[0].font.size = Pt(9.5) if cell.paragraphs[0].runs else None
            shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg}" w:val="clear"/>')
            cell._element.get_or_add_tcPr().append(shading)

    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Cm(w)

    doc.add_paragraph()  # 간격
    return table

def add_diagram_box(title, items, box_color='E3F2FD', title_color='1565C0'):
    """다이어그램용 박스"""
    p = doc.add_paragraph()
    pPr = p._element.get_or_add_pPr()
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{box_color}" w:val="clear"/>')
    pPr.append(shading)
    borders = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="8" w:space="6" w:color="{title_color}"/>'
        f'  <w:bottom w:val="single" w:sz="8" w:space="6" w:color="{title_color}"/>'
        f'  <w:left w:val="single" w:sz="8" w:space="8" w:color="{title_color}"/>'
        f'  <w:right w:val="single" w:sz="8" w:space="8" w:color="{title_color}"/>'
        f'</w:pBdr>'
    )
    pPr.append(borders)

    run = p.add_run(f'[ {title} ]\n')
    run.font.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(int(title_color[:2],16), int(title_color[2:4],16), int(title_color[4:6],16))

    for item in items:
        run = p.add_run(f'  {item}\n')
        run.font.size = Pt(9.5)
    return p

def add_flow_arrow():
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('          ↓')
    run.font.size = Pt(16)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0x21, 0x96, 0xF3)

def add_horizontal_flow(items, arrow='  →  '):
    """가로 흐름도"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, item in enumerate(items):
        if i > 0:
            run = p.add_run(arrow)
            run.font.size = Pt(12)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0x21, 0x96, 0xF3)
        run = p.add_run(f'[ {item} ]')
        run.font.size = Pt(10)
        run.font.bold = True
    return p


# ════════════════════════════════════════════════════════════
#  표지
# ════════════════════════════════════════════════════════════
for _ in range(6):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('CryptoFolio')
run.font.size = Pt(36)
run.font.bold = True
run.font.color.rgb = RGBColor(0x1a, 0x1a, 0x2e)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('인증 시스템 기술 문서')
run.font.size = Pt(24)
run.font.color.rgb = RGBColor(0x21, 0x96, 0xF3)

doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('Authentication & Authorization Architecture')
run.font.size = Pt(14)
run.font.color.rgb = RGBColor(0x75, 0x75, 0x75)
run.font.italic = True

for _ in range(4):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
lines = [
    'Spring Boot 3.4 + Spring Security 6.x + JWT + OAuth2',
    '',
    '암호화폐 포트폴리오 관리 서비스의 인증/인가 시스템',
    '금융 데이터 보호를 위한 실무급 보안 아키텍처',
    '',
    'Java 21  |  PostgreSQL 16  |  jjwt 0.12.x',
]
for line in lines:
    run = p.add_run(line + '\n')
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  목차
# ════════════════════════════════════════════════════════════
add_colored_heading('목차', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

toc_items = [
    ('1', '프로젝트 개요 및 서비스 특성', '금융 데이터를 다루는 서비스의 보안 요구사항'),
    ('2', '전체 아키텍처 개요', '레이어 구조, 패키지 구조, 의존 방향'),
    ('3', '인증 방식 비교 및 선택 근거', '세션 vs JWT, 왜 JWT를 선택했는가'),
    ('4', '자체 회원가입/로그인 상세', 'BCrypt, 계정 열거 방지, 토큰 발급'),
    ('5', 'JWT 토큰 시스템 심층 분석', 'Access/Refresh 전략, 토큰 구조, 보안 설계'),
    ('6', 'OAuth2 소셜 로그인 완전 해부', 'Authorization Code Flow, 카카오 구현'),
    ('7', 'Spring Security 필터 체인', '필터 순서, 요청 처리 흐름, 인가 규칙'),
    ('8', '회원 관리 시스템', '프로필, 비밀번호 변경, 탈퇴, 소셜 연동 해제'),
    ('9', '에러 처리 및 예외 전략', 'ErrorCode, BusinessException, GlobalExceptionHandler'),
    ('10', '디자인 패턴과 추상화', 'Factory, Strategy, Template Method, Rich Domain'),
    ('11', '데이터베이스 스키마 및 마이그레이션', 'Flyway, ERD, 인덱스 전략'),
    ('12', '환경 설정 및 시크릿 관리', '프로필 전략, ConfigurationProperties'),
    ('13', '금융 서비스 특화 보안 고려사항', 'API 키 보호, Read-Only 권한, 거래소 연동'),
    ('14', '현재 구현 보안 점검표', '완료된 보안 조치 목록'),
    ('15', '향후 보완 로드맵', '추가 보안 강화 방안'),
]

for num, title, desc in toc_items:
    p = doc.add_paragraph()
    run = p.add_run(f'{num}.  {title}')
    run.font.bold = True
    run.font.size = Pt(11)
    run = p.add_run(f'\n      {desc}')
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0x75, 0x75, 0x75)

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  1. 프로젝트 개요
# ════════════════════════════════════════════════════════════
add_colored_heading('1. 프로젝트 개요 및 서비스 특성', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

doc.add_paragraph(
    'CryptoFolio는 사용자의 암호화폐 거래소 계정과 연동하여 포트폴리오를 자동 수집하고, '
    '세금을 시뮬레이션하며, LLM 기반으로 투자 현황을 설명해주는 모바일 서비스입니다.'
)

add_colored_heading('1.1 이 서비스가 일반 서비스와 다른 점', level=2)

add_warning_box(
    '핵심 차이: 이 서비스는 사용자의 실제 금융 데이터를 다룹니다.\n'
    '- 거래소 API 키를 보관합니다 (탈취 시 자산 접근 가능)\n'
    '- 실제 거래 내역, 보유 자산 정보를 수집합니다\n'
    '- API 키에 따라 매수/매도 주문까지 가능할 수 있습니다\n\n'
    '따라서 일반 SNS나 커머스 서비스보다 훨씬 높은 수준의 보안이 요구됩니다.'
)

doc.add_paragraph(
    '이러한 특성 때문에 인증 시스템 설계 시 다음을 최우선으로 고려했습니다:'
)

items = [
    '토큰 탈취 시 피해 최소화 (짧은 Access Token 수명)',
    '세션 하이재킹 원천 차단 (Stateless JWT)',
    '비밀번호 변경 시 모든 기기 즉시 로그아웃 (Refresh Token 일괄 삭제)',
    '계정 열거 공격 방지 (통일된 에러 메시지)',
    '소셜 로그인 시 자동 계정 연동 (UX + 보안 균형)',
]
for item in items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  2. 전체 아키텍처 개요
# ════════════════════════════════════════════════════════════
add_colored_heading('2. 전체 아키텍처 개요', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

add_colored_heading('2.1 레이어 아키텍처', level=2)

doc.add_paragraph('요청은 아래 순서로 처리됩니다:')

add_horizontal_flow(['Client', 'Filter Chain', 'Controller', 'Service', 'Repository', 'DB'])

doc.add_paragraph()
add_box(
    '레이어별 역할:\n'
    '  Filter Chain  : JWT 검증, CORS 처리, 보안 헤더 삽입\n'
    '  Controller    : HTTP 요청 수신, 입력 검증(@Valid), 응답 변환\n'
    '  Service       : 비즈니스 로직, 트랜잭션 경계 관리\n'
    '  Repository    : DB 접근 (Spring Data JPA)\n'
    '  Entity        : 도메인 모델, 비즈니스 메서드 (Rich Domain Model)'
)

add_colored_heading('2.2 패키지 구조', level=2)

add_code_block(
    'com.danalfintech.cryptotax/\n'
    '├── global/              # 공통 인프라 (다른 패키지가 의존)\n'
    '│   ├── common/          # BaseTimeEntity\n'
    '│   ├── config/          # SecurityConfig, JwtConfig, CorsProperties\n'
    '│   ├── error/           # ErrorCode, BusinessException, GlobalExceptionHandler\n'
    '│   └── security/        # JwtProvider, JwtAuthenticationFilter, CustomUserDetails\n'
    '├── auth/                # 인증 (로그인, 회원가입, OAuth2, 토큰)\n'
    '│   ├── controller/      # AuthController\n'
    '│   ├── service/         # AuthService, RefreshTokenService\n'
    '│   ├── dto/             # RegisterRequest, LoginRequest, TokenResponse...\n'
    '│   └── oauth2/          # CustomOAuth2UserService, OAuth2SuccessHandler...\n'
    '│       └── userinfo/    # OAuthUserInfo, KakaoUserInfo, GoogleUserInfo...\n'
    '├── member/              # 회원 관리\n'
    '│   ├── entity/          # Member, SocialAccount, RefreshToken, Role, SocialProvider\n'
    '│   ├── repository/      # MemberRepository, SocialAccountRepository...\n'
    '│   ├── controller/      # MemberController\n'
    '│   ├── service/         # MemberService\n'
    '│   └── dto/             # MemberProfileResponse, ChangePasswordRequest...\n'
    '├── portfolio/           # 포트폴리오 관리\n'
    '├── tax/                 # 세금 시뮬레이션\n'
    '└── explanation/         # LLM 기반 설명'
)

add_colored_heading('2.3 의존 방향 규칙', level=2)

add_horizontal_flow(['Controller', 'Service', 'Repository'], '  →  ')
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('(단방향만 허용. 역방향 의존 금지)')
run.font.size = Pt(9)
run.font.italic = True

doc.add_paragraph(
    'global 패키지는 모든 도메인에서 의존하지만, global은 어떤 도메인도 의존하지 않습니다. '
    '이를 통해 도메인 간 결합도를 최소화하고, 각 도메인을 독립적으로 테스트할 수 있습니다.'
)

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  3. 인증 방식 비교 및 선택 근거
# ════════════════════════════════════════════════════════════
add_colored_heading('3. 인증 방식 비교 및 선택 근거', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

add_colored_heading('3.1 세션 기반 vs JWT 기반 인증', level=2)

add_table_with_style(
    ['구분', '세션 기반 (Session + Cookie)', 'JWT 기반 (Stateless Token)'],
    [
        ['상태 관리', '서버에 세션 저장 (Stateful)', '서버에 저장 안 함 (Stateless)'],
        ['확장성', '세션 공유 필요 (Redis 등)', '수평 확장 용이'],
        ['모바일 호환', 'Cookie 관리 복잡', 'Header 기반으로 간편'],
        ['CSRF 공격', '취약 (Cookie 자동 전송)', '안전 (수동 Header 전송)'],
        ['토큰 무효화', '세션 삭제로 즉시 가능', '만료 전 무효화 어려움'],
        ['인프라 비용', '세션 저장소 필요', '추가 인프라 불필요'],
    ],
    col_widths=[3, 6, 6]
)

add_colored_heading('3.2 CryptoFolio가 JWT를 선택한 이유', level=2)

add_success_box(
    'JWT를 선택한 핵심 이유:\n'
    '1. 모바일 앱(React Native) 클라이언트 — Cookie 기반 인증은 모바일에서 관리가 복잡\n'
    '2. 수평 확장 대비 — 별도 세션 저장소(Redis) 없이 어떤 서버에서든 인증 가능\n'
    '3. CSRF 원천 차단 — Authorization Header로 토큰 전송, Cookie 미사용\n'
    '4. MSA 전환 대비 — 향후 서비스 분리 시 토큰 검증만으로 인증 가능'
)

add_colored_heading('3.3 JWT의 단점을 어떻게 보완했는가', level=2)

doc.add_paragraph('JWT의 가장 큰 단점은 "발급 후 서버에서 무효화할 수 없다"는 점입니다. 이를 Access + Refresh 이중 토큰 전략으로 해결합니다:')

add_table_with_style(
    ['JWT 단점', '보완 전략', '구현'],
    [
        ['토큰 탈취 시\n무효화 불가', 'Access Token 수명을\n30분으로 극도로 짧게', 'jwt.access-token-expiry=1800000'],
        ['로그아웃 시\n토큰 무효화 불가', 'Refresh Token을 DB에 저장.\n로그아웃 시 DB에서 삭제', 'RefreshTokenService.logout()'],
        ['비밀번호 변경 시\n기존 토큰 유효', '비밀번호 변경 시 모든\nRefresh Token 삭제', 'logoutAllDevices(member)'],
    ],
    col_widths=[4, 5, 6]
)

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  4. 자체 회원가입/로그인 상세
# ════════════════════════════════════════════════════════════
add_colored_heading('4. 자체 회원가입/로그인 상세', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

add_colored_heading('4.1 회원가입 흐름 (AuthService.register)', level=2)

add_diagram_box('POST /auth/register', [
    '1. @Valid 검증: email 형식, password 8~20자, nickname 2~20자',
    '2. 이메일 중복 확인: existsByEmailAndDeletedFalse()',
    '   → 중복이면 DUPLICATE_EMAIL (409)',
    '3. BCrypt로 비밀번호 해싱: passwordEncoder.encode()',
    '4. Member 엔티티 생성 (role=USER, password=해시값)',
    '5. DB 저장: memberRepository.save()',
    '6. Access Token + Refresh Token 발급',
    '7. TokenResponse 반환 (201 Created)',
])

add_colored_heading('4.2 로그인 흐름 (AuthService.login)', level=2)

add_diagram_box('POST /auth/login', [
    '1. 이메일로 회원 조회: findByEmailAndDeletedFalse()',
    '   → 없으면 LOGIN_FAILED ("이메일 또는 비밀번호가 올바르지 않습니다")',
    '2. 소셜 전용 계정 확인: member.hasPassword()',
    '   → password가 null이면 SOCIAL_LOGIN_ONLY',
    '3. 비밀번호 검증: passwordEncoder.matches(raw, encoded)',
    '   → 불일치 시 LOGIN_FAILED (동일한 메시지! 계정 열거 방지)',
    '4. Access Token + Refresh Token 발급',
    '5. TokenResponse 반환 (200 OK)',
])

add_colored_heading('4.3 계정 열거 공격(Account Enumeration) 방지', level=2)

add_warning_box(
    '계정 열거 공격이란?\n'
    '공격자가 "이메일이 존재하지 않습니다" vs "비밀번호가 틀렸습니다" 메시지를 구분하여\n'
    '해당 이메일로 가입된 계정이 있는지 확인하는 공격 기법입니다.\n\n'
    '방어: 이메일 없음 / 비밀번호 틀림 모두 동일한 메시지 반환\n'
    '"이메일 또는 비밀번호가 올바르지 않습니다" (ErrorCode.LOGIN_FAILED)'
)

add_code_block(
    '// AuthService.java — 계정 열거 방지 구현\n'
    'Member member = memberRepository.findByEmailAndDeletedFalse(request.email())\n'
    '    .orElseThrow(() -> new BusinessException(ErrorCode.LOGIN_FAILED));\n'
    '                                              // ↑ "이메일 또는 비밀번호가 올바르지 않습니다"\n\n'
    'if (!passwordEncoder.matches(request.password(), member.getPassword())) {\n'
    '    throw new BusinessException(ErrorCode.LOGIN_FAILED);\n'
    '                                // ↑ 동일한 에러 코드! 구분 불가\n'
    '}'
)

add_colored_heading('4.4 비밀번호 보안 — BCrypt', level=2)

doc.add_paragraph(
    'BCrypt는 단방향 해시 함수로, 원본 비밀번호를 복원할 수 없습니다. '
    'Spring Security의 PasswordEncoder를 통해 자동으로 솔트(Salt)가 추가되며, '
    '동일한 비밀번호라도 매번 다른 해시값이 생성됩니다.'
)

add_code_block(
    '// BCrypt 해시 예시\n'
    '입력: "test1234!"\n'
    '저장: "$2a$10$N9qo8uLOickgx2ZMRZoMye..." (60자 해시)\n\n'
    '// 비밀번호 검증\n'
    'passwordEncoder.matches("test1234!", storedHash) → true/false\n'
    '// ↑ encode()가 아니라 matches()로 비교. 솔트가 해시에 포함되어 있기 때문.'
)

add_table_with_style(
    ['해싱 알고리즘', '특징', 'CryptoFolio 선택'],
    [
        ['MD5/SHA-256', '빠름 → 무차별 대입 공격에 취약', 'X'],
        ['BCrypt', '의도적으로 느림, 솔트 자동 포함, 업계 표준', 'O (현재 사용)'],
        ['Argon2', '최신, 메모리 하드, 더 강력', '향후 고려 가능'],
    ],
    col_widths=[3.5, 7, 4.5]
)

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  5. JWT 토큰 시스템 심층 분석
# ════════════════════════════════════════════════════════════
add_colored_heading('5. JWT 토큰 시스템 심층 분석', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

add_colored_heading('5.1 이중 토큰 전략 (Access + Refresh)', level=2)

add_table_with_style(
    ['', 'Access Token', 'Refresh Token'],
    [
        ['형태', 'JWT (HS256 서명)', 'UUID (opaque string)'],
        ['수명', '30분', '14일'],
        ['저장 위치\n(서버)', '저장하지 않음 (Stateless)', 'DB에 저장 (refresh_token 테이블)'],
        ['저장 위치\n(클라이언트)', '메모리 또는 SecureStorage', '메모리 또는 SecureStorage'],
        ['용도', 'API 요청 인증', 'Access Token 재발급'],
        ['무효화', '불가 (만료까지 유효)', 'DB 삭제로 즉시 무효화'],
        ['보안 등급', '탈취 시 30분간 위험', '탈취 시 14일간 위험 (DB 삭제로 방어)'],
    ],
    col_widths=[3, 6, 6]
)

add_colored_heading('5.2 Access Token 내부 구조', level=2)

add_code_block(
    '// JWT 구조: Header.Payload.Signature\n\n'
    '// Header (자동 생성)\n'
    '{\n'
    '  "alg": "HS384",     // HMAC-SHA384 서명 알고리즘\n'
    '  "typ": "JWT"\n'
    '}\n\n'
    '// Payload (Claims) — JwtProvider.createAccessToken()에서 설정\n'
    '{\n'
    '  "sub": "user@email.com",      // subject: 사용자 이메일\n'
    '  "userId": 1,                  // 사용자 DB ID\n'
    '  "role": "USER",               // 권한 (USER / ADMIN)\n'
    '  "iat": 1775203671,            // 발급 시각 (Unix timestamp)\n'
    '  "exp": 1775205471             // 만료 시각 (30분 후)\n'
    '}\n\n'
    '// Signature — 비밀키로 서명 (위변조 방지)\n'
    'HMACSHA384(base64(header) + "." + base64(payload), secretKey)'
)

add_colored_heading('5.3 왜 Refresh Token은 JWT가 아닌 UUID인가?', level=2)

add_box(
    'Refresh Token을 JWT로 만들지 않은 이유:\n\n'
    '1. Refresh Token은 서버에서 반드시 검증해야 함 → 어차피 DB 조회 필요\n'
    '2. JWT로 만들면 탈취 시 만료까지 무효화 불가\n'
    '3. UUID는 의미 없는 랜덤 문자열이라 탈취해도 정보 유출 없음\n'
    '4. DB에서 삭제하면 즉시 무효화 → 로그아웃, 비밀번호 변경 시 활용\n\n'
    '결론: Refresh Token은 "DB 조회 키"일 뿐, 자체에 정보를 담을 필요 없음'
)

add_colored_heading('5.4 토큰 발급/검증/갱신 코드 분석', level=2)

doc.add_paragraph('토큰 발급 (JwtProvider.java):')

add_code_block(
    'public String createAccessToken(Long userId, String email, String role) {\n'
    '    Date now = new Date();\n'
    '    return Jwts.builder()\n'
    '            .subject(email)                    // sub 클레임\n'
    '            .claim("userId", userId)           // 커스텀 클레임: DB ID\n'
    '            .claim("role", role)               // 커스텀 클레임: 권한\n'
    '            .issuedAt(now)                     // iat 클레임\n'
    '            .expiration(new Date(              // exp 클레임\n'
    '                now.getTime() + jwtConfig.getAccessTokenExpiry()))\n'
    '            .signWith(secretKey)               // HS384 서명\n'
    '            .compact();                        // Base64 인코딩 → 문자열\n'
    '}'
)

doc.add_paragraph('토큰 검증 (JwtAuthenticationFilter.java):')

add_code_block(
    'Claims claims = jwtProvider.validateAndGetClaims(token);\n'
    'String email = claims.getSubject();           // email 추출\n'
    'Long userId = claims.get("userId", Long.class); // userId 추출\n'
    'String role = claims.get("role", String.class);  // role 추출\n\n'
    '// CustomUserDetails 생성 → Spring Security Context에 저장\n'
    'CustomUserDetails userDetails = new CustomUserDetails(userId, email, role);\n'
    'UsernamePasswordAuthenticationToken auth =\n'
    '    new UsernamePasswordAuthenticationToken(\n'
    '        userDetails,              // principal → @AuthenticationPrincipal로 꺼냄\n'
    '        token,                    // credentials\n'
    '        userDetails.getAuthorities() // [ROLE_USER] 또는 [ROLE_ADMIN]\n'
    '    );\n'
    'SecurityContextHolder.getContext().setAuthentication(auth);'
)

add_colored_heading('5.5 토큰 갱신 흐름도', level=2)

add_diagram_box('POST /auth/refresh — Access Token 갱신', [
    '1. 클라이언트: refreshToken을 요청 Body에 담아 전송',
    '2. RefreshTokenService: DB에서 refreshToken 조회',
    '   → 없으면 INVALID_REFRESH_TOKEN (401)',
    '3. RefreshToken.isExpired() 확인',
    '   → 만료 시 DB에서 삭제 + EXPIRED_REFRESH_TOKEN (401)',
    '4. 연관된 Member 조회',
    '5. 새 Access Token 발급 (같은 userId, email, role)',
    '6. TokenResponse 반환 (새 accessToken + 기존 refreshToken)',
])

add_box(
    'Refresh Token Rotation (현재 미적용, 향후 고려):\n'
    '갱신 시 Refresh Token도 새로 발급하면 탈취된 토큰이 재사용될 때\n'
    '서버가 이를 감지하여 모든 토큰을 무효화할 수 있습니다.\n'
    '현재는 같은 Refresh Token을 유지하는 방식으로, 향후 보안 강화 시 도입 예정.'
)

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  6. OAuth2 소셜 로그인 완전 해부
# ════════════════════════════════════════════════════════════
add_colored_heading('6. OAuth2 소셜 로그인 완전 해부', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

add_colored_heading('6.1 Authorization Code Grant 흐름', level=2)

doc.add_paragraph('OAuth2에서 가장 보안이 강한 표준 인증 방식입니다. 총 6단계로 진행됩니다:')

steps = [
    ('1단계: 인증 요청', 'Client → Spring Boot',
     '사용자가 "카카오 로그인" 버튼 클릭\n'
     'GET /oauth2/authorization/kakao 요청'),
    ('2단계: 리다이렉트', 'Spring Boot → Browser → Kakao',
     'Spring Security가 카카오 인증 URL로 302 리다이렉트\n'
     'https://kauth.kakao.com/oauth/authorize?client_id=...&redirect_uri=...'),
    ('3단계: 사용자 인증', 'User → Kakao',
     '사용자가 카카오 로그인 페이지에서 인증\n'
     '동의 화면에서 개인정보 제공 동의'),
    ('4단계: 인가 코드 전달', 'Kakao → Browser → Spring Boot',
     '카카오가 브라우저에게 일회용 code 전달 (302 리다이렉트)\n'
     'GET /login/oauth2/code/kakao?code=abc123\n'
     '※ 브라우저가 localhost로 돌아오므로 로컬에서도 동작'),
    ('5단계: 토큰 교환', 'Spring Boot → Kakao (서버 간 직접 통신)',
     'Spring Boot가 code + client_secret으로 카카오 서버에 직접 요청\n'
     'POST https://kauth.kakao.com/oauth/token\n'
     '→ access_token 수신 (카카오의 access token)'),
    ('6단계: 사용자 정보 조회', 'Spring Boot → Kakao (서버 간 직접 통신)',
     'access_token으로 사용자 정보 요청\n'
     'GET https://kapi.kakao.com/v2/user/me\n'
     '→ 이메일, 닉네임, 프로바이더 ID 수신'),
]

for title, direction, desc in steps:
    add_diagram_box(f'{title}  ({direction})', desc.split('\n'))

add_colored_heading('6.2 왜 브라우저를 거치는가? (보안 설계)', level=2)

add_warning_box(
    'Q: 카카오가 직접 우리 서버에 데이터를 보내면 안 되나?\n'
    'A: 카카오 서버는 localhost에 접근할 수 없습니다.\n'
    '   외부 → 내 PC (인바운드)는 불가능하지만,\n'
    '   브라우저는 내 PC 안에 있으므로 localhost 접근이 가능합니다.\n\n'
    'Q: 5~6단계는 서버 간 직접 통신인데 어떻게 가능?\n'
    'A: 방향이 Spring Boot → 카카오 (아웃바운드)이기 때문입니다.\n'
    '   내 PC에서 인터넷으로 나가는 것은 항상 가능합니다.'
)

add_colored_heading('6.3 CustomOAuth2UserService — 3가지 시나리오', level=2)

doc.add_paragraph('소셜 로그인 시 3가지 경우를 자동으로 처리합니다:')

# 시나리오 1
add_diagram_box('시나리오 1: 이미 연결된 소셜 계정', [
    '조건: social_account 테이블에 (KAKAO, provider_id) 존재',
    '처리: 연결된 Member를 찾아 바로 로그인',
    '예시: 기존 카카오 유저가 다시 카카오 로그인',
], box_color='E8F5E9', title_color='2E7D32')

# 시나리오 2
add_diagram_box('시나리오 2: 같은 이메일로 가입된 회원 존재', [
    '조건: social_account에 없지만, users 테이블에 같은 이메일 존재',
    '처리: 기존 회원에 소셜 계정 자동 연동 (SocialAccount 생성)',
    '예시: 이메일로 가입한 유저가 처음으로 카카오 로그인',
    '주의: 이메일 소유권을 카카오가 검증했으므로 안전',
], box_color='FFF3E0', title_color='E65100')

# 시나리오 3
add_diagram_box('시나리오 3: 완전 신규 사용자', [
    '조건: social_account에도 없고, 같은 이메일의 회원도 없음',
    '처리: Member 생성 (password=null) + SocialAccount 생성',
    '특징: password가 null이므로 자체 로그인 불가, 소셜 로그인만 가능',
], box_color='E3F2FD', title_color='1565C0')

add_colored_heading('6.4 코드 분석 — CustomOAuth2UserService', level=2)

add_code_block(
    'private Member processOAuthLogin(SocialProvider provider, OAuthUserInfo userInfo) {\n'
    '    // 시나리오 1: 기존 소셜 계정\n'
    '    Optional<SocialAccount> existing = socialAccountRepository\n'
    '        .findByProviderAndProviderId(provider, userInfo.getProviderId());\n'
    '    if (existing.isPresent()) return existing.get().getMember();\n\n'
    '    // 시나리오 2: 같은 이메일 회원 존재 → 자동 연동\n'
    '    Optional<Member> memberByEmail = memberRepository\n'
    '        .findByEmailAndDeletedFalse(userInfo.getEmail());\n'
    '    if (memberByEmail.isPresent()) {\n'
    '        Member member = memberByEmail.get();\n'
    '        SocialAccount sa = SocialAccount.builder()\n'
    '            .provider(provider)\n'
    '            .providerId(userInfo.getProviderId())\n'
    '            .build();\n'
    '        member.addSocialAccount(sa);  // 양방향 연관관계 설정\n'
    '        return member;\n'
    '    }\n\n'
    '    // 시나리오 3: 신규 회원가입\n'
    '    Member newMember = Member.builder()\n'
    '        .email(userInfo.getEmail())\n'
    '        .nickname(userInfo.getNickname())\n'
    '        .role(Role.USER)\n'
    '        .build();  // password=null → 소셜 전용\n'
    '    SocialAccount sa = SocialAccount.builder()...build();\n'
    '    newMember.addSocialAccount(sa);\n'
    '    return memberRepository.save(newMember);\n'
    '}'
)

add_colored_heading('6.5 프로바이더 추상화 — Strategy + Factory 패턴', level=2)

doc.add_paragraph(
    '각 소셜 로그인 프로바이더(카카오, 구글, 네이버)마다 응답 JSON 형식이 다릅니다. '
    '이를 OAuthUserInfo 인터페이스와 Factory 패턴으로 통일합니다.'
)

add_code_block(
    '// 인터페이스 (Strategy 패턴)\n'
    'public interface OAuthUserInfo {\n'
    '    String getProviderId();  // 프로바이더의 고유 사용자 ID\n'
    '    String getEmail();      // 이메일\n'
    '    String getNickname();   // 닉네임\n'
    '}\n\n'
    '// 구현체별 JSON 파싱이 다름\n'
    '카카오: attributes → kakao_account → profile → nickname  (3단계 중첩)\n'
    '구글:  attributes → name                                  (1단계 플랫)\n'
    '네이버: attributes → response → name                      (2단계 래핑)'
)

add_code_block(
    '// Factory 패턴 — 프로바이더에 따라 구현체 자동 선택\n'
    'public class OAuthUserInfoFactory {\n'
    '    public static OAuthUserInfo create(SocialProvider provider,\n'
    '                                       Map<String, Object> attributes) {\n'
    '        return switch (provider) {\n'
    '            case KAKAO  -> new KakaoUserInfo(attributes);\n'
    '            case GOOGLE -> new GoogleUserInfo(attributes);\n'
    '            case NAVER  -> new NaverUserInfo(attributes);\n'
    '        };\n'
    '    }\n'
    '}'
)

add_success_box(
    'OCP(Open-Closed Principle) 준수:\n'
    '새 프로바이더(예: Apple) 추가 시 해야 할 일:\n'
    '1. SocialProvider enum에 APPLE 추가\n'
    '2. AppleUserInfo 구현 클래스 생성\n'
    '3. OAuthUserInfoFactory switch에 case 추가\n'
    '4. application.yml에 Apple OAuth2 설정\n\n'
    '기존 코드(CustomOAuth2UserService, OAuth2SuccessHandler 등)는 수정 불필요!'
)

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  7. Spring Security 필터 체인
# ════════════════════════════════════════════════════════════
add_colored_heading('7. Spring Security 필터 체인', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

add_colored_heading('7.1 필터 체인 처리 순서', level=2)

doc.add_paragraph('모든 HTTP 요청은 아래 필터들을 순서대로 통과합니다:')

filters = [
    ('SecurityContextHolderFilter', '보안 컨텍스트 초기화'),
    ('CorsFilter', 'CORS 정책 적용 (허용된 출처만 통과)'),
    ('HeaderWriterFilter', '보안 헤더 추가 (X-Frame-Options, CSP)'),
    ('LogoutFilter', '로그아웃 처리'),
    ('OAuth2AuthorizationRequestRedirectFilter', 'OAuth2 인증 요청 → 카카오 리다이렉트'),
    ('OAuth2LoginAuthenticationFilter', 'OAuth2 콜백 처리 (code → 토큰 교환)'),
    ('JwtAuthenticationFilter ★', 'JWT 토큰 검증 + SecurityContext 설정'),
    ('AuthorizationFilter', '인가 규칙 적용 (permitAll, authenticated, hasRole)'),
]

for name, desc in filters:
    p = doc.add_paragraph()
    if '★' in name:
        run = p.add_run(f'  ▶ {name}')
        run.font.bold = True
        run.font.color.rgb = RGBColor(0xE6, 0x51, 0x00)
    else:
        run = p.add_run(f'  ○ {name}')
        run.font.bold = True
    run = p.add_run(f'  —  {desc}')
    run.font.size = Pt(9.5)

add_colored_heading('7.2 JwtAuthenticationFilter 상세', level=2)

add_code_block(
    '// JwtAuthenticationFilter — OncePerRequestFilter 상속\n\n'
    '1. 헤더 확인: Authorization: Bearer {token}\n'
    '   → 없으면 필터 통과 (인증 없이 진행)\n\n'
    '2. 토큰 검증: jwtProvider.validateAndGetClaims(token)\n'
    '   → ExpiredJwtException: 401 + TOKEN_EXPIRED\n'
    '   → JwtException: 401 + INVALID_TOKEN\n\n'
    '3. Claims에서 정보 추출: email, userId, role\n\n'
    '4. CustomUserDetails 생성 + SecurityContext에 저장\n\n'
    '5. shouldNotFilter(): /auth/**, /oauth2/** 경로는 스킵'
)

add_colored_heading('7.3 SecurityConfig 인가 규칙', level=2)

add_table_with_style(
    ['경로 패턴', '접근 권한', '설명'],
    [
        ['/auth/**', 'permitAll', '로그인, 회원가입, 토큰 갱신'],
        ['/oauth2/**', 'permitAll', 'OAuth2 소셜 로그인'],
        ['/login/oauth2/code/**', 'permitAll', 'OAuth2 콜백 URL'],
        ['/swagger-ui/**', 'permitAll', 'API 문서 (prod에서 비활성화)'],
        ['/actuator/**', 'permitAll', '헬스 체크 엔드포인트'],
        ['/api/admin/**', 'hasRole("ADMIN")', '관리자 전용 API'],
        ['그 외 모든 요청', 'authenticated', 'JWT 인증 필수'],
    ],
    col_widths=[4.5, 3.5, 7]
)

add_colored_heading('7.4 보안 헤더 설정', level=2)

add_table_with_style(
    ['헤더', '값', '방어 대상'],
    [
        ['X-Frame-Options', 'DENY', 'Clickjacking 공격 (iframe 삽입 방지)'],
        ['Content-Security-Policy', "script-src 'self'", 'XSS 공격 (외부 스크립트 차단)'],
        ['Session Policy', 'STATELESS', '세션 고정 공격 원천 차단'],
        ['CSRF', 'disabled', 'JWT+Header 방식이므로 CSRF 불필요'],
    ],
    col_widths=[4, 4, 7]
)

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  8. 회원 관리 시스템
# ════════════════════════════════════════════════════════════
add_colored_heading('8. 회원 관리 시스템', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

add_colored_heading('8.1 API 엔드포인트 목록', level=2)

add_table_with_style(
    ['Method', 'Path', '설명', '상태코드'],
    [
        ['GET', '/api/members/me', '내 프로필 조회', '200'],
        ['PUT', '/api/members/me', '닉네임 수정', '200'],
        ['PUT', '/api/members/me/password', '비밀번호 변경', '200'],
        ['DELETE', '/api/members/me', '회원 탈퇴 (논리 삭제)', '204'],
        ['GET', '/api/members/me/social', '연결된 소셜 계정 목록', '200'],
        ['DELETE', '/api/members/me/social/{provider}', '소셜 연동 해제', '204'],
    ],
    col_widths=[2, 6, 4, 2]
)

add_box(
    '보안 설계: /api/members/me 패턴\n'
    'URL에 사용자 ID를 노출하지 않고 JWT에서 추출한 사용자 정보만 사용합니다.\n'
    '이를 통해 IDOR(Insecure Direct Object Reference) 공격을 원천 차단합니다.\n'
    '→ /api/members/123 (X, 다른 사용자 접근 가능)\n'
    '→ /api/members/me  (O, 인증된 사용자만 자기 정보 접근)'
)

add_colored_heading('8.2 비밀번호 변경 흐름', level=2)

add_diagram_box('PUT /api/members/me/password', [
    '1. 소셜 전용 계정 확인: member.hasPassword()',
    '   → false면 SOCIAL_LOGIN_ONLY (소셜 계정은 비밀번호 없음)',
    '2. 현재 비밀번호 확인: passwordEncoder.matches(current, stored)',
    '   → 불일치 시 PASSWORD_MISMATCH',
    '3. 새 비밀번호 중복 확인: !passwordEncoder.matches(new, stored)',
    '   → 같으면 SAME_PASSWORD',
    '4. BCrypt 해싱 후 저장: member.updatePassword(encoded)',
    '5. 모든 Refresh Token 삭제: logoutAllDevices(member)',
    '   → 모든 기기에서 즉시 로그아웃 (재로그인 강제)',
])

add_warning_box(
    '왜 비밀번호 변경 시 모든 기기를 로그아웃 시키는가?\n\n'
    '비밀번호가 탈취되어 변경하는 상황일 수 있습니다.\n'
    '이때 기존 세션(Refresh Token)을 유지하면 공격자가 여전히 토큰을 갱신할 수 있습니다.\n'
    '모든 Refresh Token을 삭제하면 Access Token 만료(30분) 후 공격자의 접근이 차단됩니다.'
)

add_colored_heading('8.3 회원 탈퇴 (논리 삭제 + 개인정보 마스킹)', level=2)

add_diagram_box('DELETE /api/members/me — 회원 탈퇴', [
    '1. Refresh Token 전부 삭제 (전 기기 로그아웃)',
    '2. 소셜 연동 전부 해제 (SocialAccount 삭제)',
    '3. member.withdraw() 호출:',
    '   email    → "withdrawn_1@deleted.com" (마스킹)',
    '   nickname → "탈퇴한 사용자" (마스킹)',
    '   password → null (제거)',
    '   deleted  → true',
    '   deletedAt → 현재 시각',
    '4. (스케줄러, 향후) 30일 후 물리 삭제',
])

add_box(
    '왜 바로 삭제하지 않고 논리 삭제를 사용하는가?\n\n'
    '1. 실수로 탈퇴한 사용자의 복구 가능 (30일 유예 기간)\n'
    '2. 탈퇴 사유 분석을 위한 데이터 보존\n'
    '3. FK 참조 무결성 유지 (거래 내역 등 연관 데이터)\n'
    '4. 개인정보보호법 준수: 개인정보는 마스킹하되, 서비스 데이터는 일정 기간 보존'
)

add_colored_heading('8.4 소셜 연동 해제 안전장치', level=2)

add_code_block(
    '// MemberService.unlinkSocialAccount()\n'
    'long socialCount = socialAccountRepository.countByMember(member);\n'
    'if (socialCount <= 1 && !member.hasPassword()) {\n'
    '    throw new BusinessException(ErrorCode.CANNOT_UNLINK_SOCIAL);\n'
    '    // "최소 1개의 로그인 수단이 필요합니다"\n'
    '}\n\n'
    '// 남은 로그인 수단이 있을 때만 해제 허용\n'
    '// 경우의 수:\n'
    '//   비밀번호 O + 소셜 1개 → 해제 가능 (비밀번호로 로그인)\n'
    '//   비밀번호 X + 소셜 2개 → 해제 가능 (다른 소셜로 로그인)\n'
    '//   비밀번호 X + 소셜 1개 → 해제 불가 (로그인 수단 0이 됨!)'
)

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  9. 에러 처리 및 예외 전략
# ════════════════════════════════════════════════════════════
add_colored_heading('9. 에러 처리 및 예외 전략', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

add_colored_heading('9.1 에러 처리 아키텍처', level=2)

add_horizontal_flow(['BusinessException', 'GlobalExceptionHandler', 'ErrorResponse(JSON)'])

add_code_block(
    '// 응답 예시\n'
    '{\n'
    '  "code": "A005",\n'
    '  "message": "이메일 또는 비밀번호가 올바르지 않습니다.",\n'
    '  "status": 401,\n'
    '  "timestamp": "2026-04-03T17:06:54.911974",\n'
    '  "errors": []       // 검증 에러 시 필드별 에러 목록\n'
    '}'
)

add_colored_heading('9.2 ErrorCode 분류 체계', level=2)

add_table_with_style(
    ['접두사', '도메인', '코드 범위', '예시'],
    [
        ['C', '공통 (Common)', 'C001~C005', 'INTERNAL_SERVER_ERROR, UNAUTHORIZED'],
        ['A', '인증 (Auth)', 'A001~A006', 'INVALID_TOKEN, LOGIN_FAILED'],
        ['M', '회원 (Member)', 'M001~M005', 'DUPLICATE_EMAIL, PASSWORD_MISMATCH'],
        ['COL', '수집 (Collection)', 'COL001~', 'API 키 검증, 수집 중복'],
        ['EX', '거래소 (Exchange)', 'EX001~', '거래소 API 에러'],
    ],
    col_widths=[2.5, 4, 3, 5.5]
)

add_colored_heading('9.3 에러 메시지 보안', level=2)

add_warning_box(
    '보안 원칙: 에러 메시지에 내부 정보를 노출하지 않는다\n\n'
    '1. 스택 트레이스: 로그에만 기록, 클라이언트에 절대 노출하지 않음\n'
    '2. DB 쿼리 에러: "서버 내부 오류가 발생했습니다" 통일 메시지\n'
    '3. 계정 정보: "이메일이 존재하지 않습니다" 대신 "이메일 또는 비밀번호가 올바르지 않습니다"\n'
    '4. 비밀번호: 로그에 절대 출력하지 않음'
)

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  10. 디자인 패턴과 추상화
# ════════════════════════════════════════════════════════════
add_colored_heading('10. 디자인 패턴과 추상화', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

patterns = [
    ('Strategy 패턴', 'OAuthUserInfo 인터페이스',
     'OAuthUserInfo 인터페이스를 통해 각 프로바이더의 응답 파싱 로직을 캡슐화합니다.\n'
     '구현체: KakaoUserInfo, GoogleUserInfo, NaverUserInfo\n'
     '런타임에 프로바이더에 따라 적절한 구현체가 선택됩니다.',
     'OAuthUserInfo 인터페이스\n'
     '├── KakaoUserInfo  (중첩 구조 파싱)\n'
     '├── GoogleUserInfo (플랫 구조 파싱)\n'
     '└── NaverUserInfo  (래핑 구조 파싱)'),

    ('Factory 패턴', 'OAuthUserInfoFactory',
     'SocialProvider enum 값에 따라 적절한 OAuthUserInfo 구현체를 생성합니다.\n'
     '클라이언트(CustomOAuth2UserService)는 구체적인 구현 클래스를 알 필요가 없습니다.',
     'OAuthUserInfoFactory.create(KAKAO, attributes)\n'
     '→ new KakaoUserInfo(attributes)  // 자동 선택'),

    ('Template Method 패턴', 'OncePerRequestFilter',
     'JwtAuthenticationFilter는 Spring의 OncePerRequestFilter를 상속합니다.\n'
     '프레임워크가 doFilter() 호출 구조를 제어하고,\n'
     '우리는 doFilterInternal()과 shouldNotFilter()만 구현합니다.',
     'OncePerRequestFilter (Spring 프레임워크)\n'
     '├── doFilter()              → 프레임워크가 제어\n'
     '├── doFilterInternal()      → 우리가 구현 (JWT 검증)\n'
     '└── shouldNotFilter()       → 우리가 구현 (/auth/** 스킵)'),

    ('Rich Domain Model', 'Member 엔티티',
     '엔티티가 자신의 상태를 직접 변경하는 비즈니스 메서드를 갖습니다.\n'
     '서비스 레이어는 흐름을 조율할 뿐, 엔티티 필드를 직접 조작하지 않습니다.\n'
     'Setter 사용 금지. 의미 있는 메서드명 사용.',
     'Member.withdraw()          → 탈퇴 + 마스킹 일괄 처리\n'
     'Member.updatePassword()    → 인코딩된 비밀번호 저장\n'
     'Member.addSocialAccount()  → 양방향 연관관계 설정\n'
     'RefreshToken.isExpired()   → 만료 여부 자체 판단'),

    ('Builder 패턴', 'Lombok @Builder',
     '생성자에 많은 파라미터가 필요한 엔티티/DTO를 가독성 있게 생성합니다.\n'
     '@Builder.Default로 기본값을 설정합니다.',
     'Member.builder()\n'
     '    .email("user@test.com")\n'
     '    .nickname("닉네임")\n'
     '    .role(Role.USER)        // @Builder.Default 사용\n'
     '    .build();'),

    ('Record 패턴', 'Java Record DTO',
     '모든 DTO를 Java Record로 선언하여 불변성을 보장합니다.\n'
     'equals(), hashCode(), toString()이 자동 생성됩니다.\n'
     'Lombok 어노테이션 불필요.',
     'record TokenResponse(\n'
     '    String accessToken,\n'
     '    String refreshToken,\n'
     '    long accessTokenExpiresIn\n'
     ') {}   // 이게 전부! getter, constructor 자동'),
]

for name, location, desc, diagram in patterns:
    add_colored_heading(f'10.{patterns.index((name,location,desc,diagram))+1} {name}', level=2)
    add_box(f'적용 위치: {location}')
    doc.add_paragraph(desc)
    add_code_block(diagram)

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  11. 데이터베이스 스키마
# ════════════════════════════════════════════════════════════
add_colored_heading('11. 데이터베이스 스키마 및 마이그레이션', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

add_colored_heading('11.1 ERD (Entity Relationship Diagram)', level=2)

add_code_block(
    '┌─────────────────────────────────────┐\n'
    '│              users                  │\n'
    '├─────────────────────────────────────┤\n'
    '│ PK  id          BIGSERIAL           │\n'
    '│     email       VARCHAR UNIQUE      │\n'
    '│     password    VARCHAR (nullable)   │\n'
    '│     nickname    VARCHAR(100)         │\n'
    '│     role        VARCHAR(20)          │\n'
    '│     deleted     BOOLEAN              │\n'
    '│     deleted_at  TIMESTAMP            │\n'
    '│     created_at  TIMESTAMP            │\n'
    '│     updated_at  TIMESTAMP            │\n'
    '└──────────┬──────────────────────────┘\n'
    '           │ 1\n'
    '           │\n'
    '    ┌──────┴──────┐\n'
    '    │  N           │  N\n'
    '┌───┴──────────────┴───┐   ┌─────────────────────────┐\n'
    '│   social_account     │   │    refresh_token         │\n'
    '├───────────────────────┤   ├─────────────────────────┤\n'
    '│ PK  id      BIGSERIAL│   │ PK  id      BIGSERIAL   │\n'
    '│ FK  user_id BIGINT   │   │ FK  user_id BIGINT      │\n'
    '│     provider VARCHAR │   │     token   VARCHAR(512) │\n'
    '│     provider_id      │   │     expiry_date TIMESTAMP│\n'
    '│     created_at       │   │     created_at TIMESTAMP │\n'
    '│     updated_at       │   └─────────────────────────┘\n'
    '├───────────────────────┤\n'
    '│ UQ (provider,         │\n'
    '│     provider_id)      │\n'
    '└───────────────────────┘'
)

add_colored_heading('11.2 Flyway 마이그레이션 전략', level=2)

add_table_with_style(
    ['버전', '파일명', '내용'],
    [
        ['V1', 'init_schema.sql', 'users, exchange_api_keys 테이블 생성'],
        ['V2', 'collection_tables.sql', 'collection_jobs, sync_cursors 생성'],
        ['V3', 'trade_asset_tables.sql', 'trades, assets 테이블 생성'],
        ['V4', 'collection_job_active_constraint.sql', '동시 수집 방지 부분 인덱스'],
        ['V5', 'auth_schema_additions.sql', 'users에 auth 컬럼 추가,\nsocial_account, refresh_token 생성'],
    ],
    col_widths=[1.5, 6.5, 7]
)

add_box(
    'Flyway 선택 이유:\n'
    '- JPA의 ddl-auto(create/update)는 프로덕션에서 위험 (데이터 손실 가능)\n'
    '- Flyway는 버전 관리된 SQL로 안전한 스키마 변경 보장\n'
    '- 팀원 간 스키마 동기화 자동화\n'
    '- ddl-auto=validate로 엔티티-스키마 불일치 즉시 감지'
)

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  12. 환경 설정 및 시크릿 관리
# ════════════════════════════════════════════════════════════
add_colored_heading('12. 환경 설정 및 시크릿 관리', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

add_colored_heading('12.1 프로필 전략', level=2)

add_table_with_style(
    ['파일', '용도', '시크릿 처리'],
    [
        ['application.yml', '공통 설정 (프로필 무관)', '${ENV_VAR} 참조만. 기본값 없음'],
        ['application-local.yml', '로컬 개발 환경', '개발용 기본값 허용 (:fallback)'],
        ['application-prod.yml', '프로덕션 환경', '환경변수 필수. 누락 시 기동 실패'],
    ],
    col_widths=[4, 5, 6]
)

add_warning_box(
    '시크릿 관리 원칙:\n'
    '1. YML 파일에 비밀번호, API 키, JWT 시크릿을 평문으로 절대 넣지 않는다\n'
    '2. .env 파일은 .gitignore 대상 (Git에 올라가지 않음)\n'
    '3. .env.example에 모든 환경변수를 문서화 (값은 비움)\n'
    '4. 프로덕션은 AWS SSM Parameter Store 또는 Secrets Manager 사용 예정'
)

add_colored_heading('12.2 @ConfigurationProperties 패턴', level=2)

doc.add_paragraph(
    '@Value 어노테이션 대신 @ConfigurationProperties를 사용합니다. '
    '타입 안전, IDE 자동완성, 테스트 용이성을 확보합니다.'
)

add_code_block(
    '// @Value 방식 (비추천)\n'
    '@Value("${jwt.secret}")\n'
    'private String secret;  // 오타 시 런타임 에러, IDE 지원 부족\n\n'
    '// @ConfigurationProperties 방식 (추천, 현재 사용)\n'
    '@Getter @Setter\n'
    '@Configuration\n'
    '@ConfigurationProperties(prefix = "jwt")\n'
    'public class JwtConfig {\n'
    '    private String secret;           // yml의 jwt.secret과 자동 바인딩\n'
    '    private long accessTokenExpiry;  // jwt.access-token-expiry\n'
    '    private long refreshTokenExpiry; // jwt.refresh-token-expiry\n'
    '}'
)

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  13. 금융 서비스 특화 보안 고려사항
# ════════════════════════════════════════════════════════════
add_colored_heading('13. 금융 서비스 특화 보안 고려사항', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

add_colored_heading('13.1 거래소 API 키 보호 — 가장 중요한 보안 이슈', level=2)

add_warning_box(
    '핵심 위험: 거래소 API 키가 탈취되면?\n\n'
    '- 사용자의 보유 자산 정보 유출\n'
    '- 거래 내역 전체 조회 가능\n'
    '- 최악의 경우: 매수/매도 주문 실행 가능 (API 키 권한에 따라)\n'
    '- 이는 단순 개인정보 유출을 넘어 실질적 금전 피해로 이어질 수 있음'
)

add_colored_heading('13.2 Read-Only 권한 전략 (인사이트)', level=2)

add_success_box(
    '핵심 전략: 거래소 API 키를 읽기 전용으로 제한\n\n'
    '대부분의 거래소는 API 키 생성 시 권한을 세분화합니다:\n'
    '- Read-Only (조회만): 잔고, 거래 내역, 주문 내역 조회\n'
    '- Trade (거래): 매수/매도 주문\n'
    '- Withdraw (출금): 자금 이체\n\n'
    'CryptoFolio는 Read-Only 권한의 API 키만 사용하도록 가이드해야 합니다.\n'
    '→ 사용자 등록 시 "거래/출금 권한이 없는 API 키를 생성하세요" 안내\n'
    '→ 키 등록 시 권한 검증 API를 호출하여 Read-Only인지 확인\n'
    '→ Trade/Withdraw 권한이 있으면 등록 거부 또는 경고 표시'
)

add_colored_heading('13.3 API 키 저장 시 암호화', level=2)

doc.add_paragraph('거래소 API 키는 DB에 저장할 때 반드시 암호화해야 합니다:')

add_table_with_style(
    ['구분', '현재 상태', '향후 계획'],
    [
        ['API 키 저장', 'DB 저장 (구현 예정)', 'AES-256 암호화 후 저장'],
        ['암호화 키 관리', '-', 'AWS KMS 또는 별도 키 관리 서비스'],
        ['전송 구간', 'HTTPS (TLS)', '유지'],
        ['접근 제어', 'JWT 인증', '+ IP 허용목록, 2FA'],
    ],
    col_widths=[4, 5, 6]
)

add_colored_heading('13.4 추가 보안 레이어 — 거래소 연동 시', level=2)

items = [
    'IP 허용목록 (IP Whitelist): 거래소 API 키에 서버 IP만 등록하여 다른 곳에서 사용 불가',
    '요청 빈도 제한 (Rate Limiting): 거래소별 API 호출 한도 준수 (Redis 기반 구현 완료)',
    'API 키 유효성 검증: 등록 시 실제 거래소에 테스트 요청하여 키 유효성 확인',
    '감사 로그 (Audit Log): 누가 언제 어떤 데이터에 접근했는지 기록',
    '알림 시스템: 비정상적인 접근 패턴 감지 시 사용자에게 알림',
]
for item in items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  14. 현재 구현 보안 점검표
# ════════════════════════════════════════════════════════════
add_colored_heading('14. 현재 구현 보안 점검표', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

checks = [
    ('인증', [
        ('O', 'JWT Stateless 인증 (세션 없음)'),
        ('O', 'Access Token 30분 + Refresh Token 14일'),
        ('O', 'Refresh Token DB 저장 + 즉시 무효화'),
        ('O', '비밀번호 변경 시 모든 기기 로그아웃'),
        ('O', 'BCrypt 비밀번호 해싱'),
        ('O', 'OAuth2 소셜 로그인 (카카오, 구글, 네이버 코드 준비)'),
    ]),
    ('인가', [
        ('O', '역할 기반 접근 제어 (ROLE_USER, ROLE_ADMIN)'),
        ('O', '/api/members/me 패턴으로 IDOR 방지'),
        ('O', 'JWT 필터에서 경로별 인증 스킵 처리'),
    ]),
    ('공격 방어', [
        ('O', 'CSRF 비활성화 (JWT+Header 방식이므로 불필요)'),
        ('O', 'CORS 명시적 출처 제한 (와일드카드 미사용)'),
        ('O', 'X-Frame-Options: DENY (Clickjacking 방지)'),
        ('O', 'CSP: script-src self (XSS 방지)'),
        ('O', '계정 열거 공격 방지 (통일된 에러 메시지)'),
        ('O', '소셜 연동 해제 시 최소 로그인 수단 보장'),
    ]),
    ('데이터 보호', [
        ('O', '논리 삭제 + 개인정보 마스킹'),
        ('O', '환경변수 기반 시크릿 관리 (.env)'),
        ('O', '에러 응답에 스택 트레이스 미노출'),
        ('O', '비밀번호 로그 출력 금지'),
    ]),
]

for category, items in checks:
    add_colored_heading(f'{category}', level=2)
    for status, desc in items:
        p = doc.add_paragraph()
        if status == 'O':
            run = p.add_run('  ✓  ')
            run.font.color.rgb = RGBColor(0x4C, 0xAF, 0x50)
            run.font.bold = True
        else:
            run = p.add_run('  △  ')
            run.font.color.rgb = RGBColor(0xFF, 0x98, 0x00)
            run.font.bold = True
        run = p.add_run(desc)
        run.font.size = Pt(10.5)

doc.add_page_break()


# ════════════════════════════════════════════════════════════
#  15. 향후 보완 로드맵
# ════════════════════════════════════════════════════════════
add_colored_heading('15. 향후 보완 로드맵', level=1, color=RGBColor(0x1a, 0x1a, 0x2e))

roadmap = [
    ('높음', 'Refresh Token Rotation',
     '토큰 갱신 시 Refresh Token도 새로 발급. 탈취된 토큰 재사용 감지 가능.'),
    ('높음', '거래소 API 키 AES-256 암호화',
     'DB에 평문 저장 대신 암호화. 암호화 키는 AWS KMS로 관리.'),
    ('높음', 'Read-Only API 키 권한 검증',
     '거래소 키 등록 시 Trade/Withdraw 권한 여부 확인. 읽기 전용만 허용.'),
    ('중간', '로그인 시도 횟수 제한',
     '5회 실패 시 계정 잠금 또는 딜레이. 무차별 대입 공격 방지.'),
    ('중간', '2FA (2단계 인증)',
     'TOTP(Google Authenticator) 기반 2단계 인증. 금융 서비스 권장.'),
    ('중간', 'Access Token 블랙리스트',
     'Redis에 로그아웃된 Access Token을 저장. 만료 전 즉시 무효화.'),
    ('중간', '감사 로그 (Audit Log)',
     '로그인, 비밀번호 변경, API 키 등록 등 주요 이벤트 기록.'),
    ('낮음', 'Argon2 비밀번호 해싱',
     'BCrypt에서 Argon2로 업그레이드. 더 강력한 메모리 하드 해싱.'),
    ('낮음', 'JWT 키 로테이션',
     '정기적으로 JWT 서명 키를 교체. kid(Key ID) 헤더로 키 식별.'),
    ('낮음', '비정상 접근 탐지',
     '동시 다중 지역 로그인, 짧은 시간 내 대량 API 호출 등 감지.'),
]

add_table_with_style(
    ['우선순위', '항목', '설명'],
    [[p, n, d] for p, n, d in roadmap],
    col_widths=[2.5, 5, 7.5]
)

doc.add_paragraph()

add_success_box(
    '최종 목표:\n'
    '사용자의 금융 데이터를 "내 돈처럼" 보호하는 시스템.\n'
    '해킹되더라도 피해를 최소화하는 다층 방어(Defense in Depth) 아키텍처.\n'
    'Read-Only 권한 제한으로 최악의 경우에도 자산 이동 불가 보장.'
)

# ─── 마지막 페이지 ───
doc.add_page_break()

for _ in range(8):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('— End of Document —')
run.font.size = Pt(14)
run.font.color.rgb = RGBColor(0x99, 0x99, 0x99)
run.font.italic = True

doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('CryptoFolio Authentication Architecture Document')
run.font.size = Pt(10)
run.font.color.rgb = RGBColor(0xAA, 0xAA, 0xAA)

# ─── 저장 ───
output_path = '/Users/heojunjae/Desktop/cryptofolio/CryptoFolio_인증시스템_기술문서.docx'
doc.save(output_path)
print(f'문서 생성 완료: {output_path}')
