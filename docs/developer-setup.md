# 개발자 설정

## 환경변수

기본값은 `.env.example`을 참고합니다. 비밀값을 Git에 commit하지 마세요.

| 변수 | 설명 |
|---|---|
| `DJANGO_SETTINGS_MODULE` | `config.settings.dev` 또는 `config.settings.prod` |
| `DJANGO_SECRET_KEY` | Django 서명 키 |
| `DATABASE_URL` | PostgreSQL 또는 SQLite URL |
| `CORS_ALLOWED_ORIGINS` | 쿠키 요청을 허용할 스토어 origin |
| `CSRF_TRUSTED_ORIGINS` | CSRF 신뢰 origin |
| `VITE_API_BASE_URL` | 브라우저가 접근할 backend URL |
| `API_BASE_URL` | Streamlit 컨테이너가 접근할 backend URL |
| `USE_S3` | S3 저장소 사용 여부 |

## 설정 계층

- `base.py`: 앱, DB, REST, Wagtail, 저장소, 업로드 제한
- `dev.py`: 디버그, testserver, 콘솔 이메일
- `prod.py`: HTTPS redirect, HSTS, secure cookie

운영에서는 reverse proxy에서 다음과 같은 CSP를 추가하는 것을 권장합니다.

```text
Content-Security-Policy:
  default-src 'self';
  img-src 'self' data: https:;
  media-src 'self' https:;
  frame-src https://www.youtube.com https://youtube.com;
  style-src 'self' 'unsafe-inline' https://fonts.googleapis.com;
  font-src 'self' https://fonts.gstatic.com;
  script-src 'self';
  connect-src 'self' https://api.example.com;
```

실제 도메인과 외부 자산에 맞춰 최소 허용 목록으로 조정하세요. 업로드 미디어는 앱 도메인과 다른 전용 미디어 도메인/CDN에서 제공하는 편이 안전합니다.

## DB와 시드

```bash
cd apps/backend
python manage.py makemigrations
python manage.py migrate
python manage.py seed_demo
```

`seed_demo`는 idempotent하게 역할, 계정, 카테고리, 상품, 옵션, 이미지, Wagtail 홈과 사이트 설정을 생성합니다.

## S3

1. 버킷과 최소 권한 IAM 사용자를 생성합니다.
2. `.env`에서 `USE_S3=true`와 AWS 변수를 설정합니다.
3. 버킷 CORS에 실제 스토어/관리자 origin만 허용합니다.
4. 사용자 업로드 prefix에 실행 권한이 없는 `Content-Type` 정책을 적용합니다.
5. 기존 로컬 미디어를 동기화하고 URL을 확인합니다.
6. 백업, 버저닝, 수명주기 정책을 활성화합니다.

MinIO, Cloudflare R2 같은 S3 호환 서비스도 endpoint URL을 바꿔 사용할 수 있습니다.

## 결제

도메인 서비스는 `PaymentGateway.charge(order=...)`만 호출합니다. PG 구현체는 다음을 책임져야 합니다.

- 주문번호 기반 idempotency
- 서버에서 금액 재계산
- 승인 응답 저장
- 웹훅 서명과 중복 이벤트 검증
- 취소/환불 상태 전이
- 네트워크 타임아웃 후 조회/복구

## 보안

- SessionAuthentication은 unsafe method에 CSRF 토큰을 요구합니다.
- 쿠키는 HttpOnly, SameSite=Lax이며 운영에서 Secure입니다.
- 관리자/미디어 API는 그룹 권한을 검사합니다.
- serializer와 model validator가 파일 크기·확장자·MIME를 검사합니다.
- `nosniff`, HSTS, HTTPS redirect는 운영 설정에 포함됩니다.
- 실제 운영에서는 바이러스 검사, rate limit, 감사 로그 보존을 추가하세요.

## CI

GitHub Actions는 다음을 수행합니다.

1. backend migrate, pytest, coverage, ruff
2. storefront ESLint와 production build
3. backend/storefront 실행 후 Playwright
4. main 브랜치에서 세 Docker 이미지 빌드

