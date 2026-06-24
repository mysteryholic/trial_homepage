# 포우앤코 웹샵

네이버 스마트스토어처럼 운영자가 전시를 쉽게 바꾸는 반려동물 굿즈 웹샵 데모입니다. 고객용 React 스토어, Django/Wagtail 관리자와 API, Streamlit 리뷰 앱을 하나의 모노레포로 구성했습니다.

## Assumptions

- 실제 결제·배송사·알림톡은 연결하지 않고 교체 가능한 `PaymentGateway` 인터페이스와 성공형 stub을 사용합니다.
- 브랜드·상품·이미지는 특정 상점을 복제하지 않은 일반화된 데모 콘텐츠입니다.
- 운영 DB는 PostgreSQL, 빠른 로컬 데모와 테스트는 SQLite를 지원합니다.
- 미디어는 로컬 저장소가 기본이며 환경변수로 S3 호환 저장소로 전환합니다.
- v1 편집 UX는 자유 배치 캔버스가 아니라 Wagtail StreamField 블록, 미리보기, 발행, 리비전/롤백을 사용합니다.

## Architecture Summary

```text
고객 브라우저 ──> React/Vite storefront ─┐
                                          ├──> Django + DRF ──> PostgreSQL/SQLite
운영자 ─────────> Wagtail admin ──────────┤          └───────> Local media/S3
리뷰어 ─────────> Streamlit review app ───┘
```

- Backend/Admin/CMS: Django 4.2, Wagtail 6.3 LTS, DRF, drf-spectacular
- Storefront: React, Vite, TypeScript strict, React Router
- Review: Streamlit + API health/fallback JSON
- Auth/RBAC: Django session cookie, CSRF, Groups/Permissions
- Test: pytest, Playwright
- Infra: Docker, Docker Compose, GitHub Actions

## 빠른 실행

Docker Compose가 가장 간단합니다.

```bash
cp .env.example .env
docker compose up --build
```

구형/별도 Compose 설치에서는 다음 명령도 같습니다.

```bash
docker-compose up --build
```

접속 주소:

- 스토어: http://localhost:5173
- Wagtail 관리자: http://localhost:8000/admin/
- API 문서: http://localhost:8000/api/docs/
- Streamlit 리뷰 앱: http://localhost:8501

데모 계정:

| 역할 | 아이디 | 비밀번호 |
|---|---|---|
| superadmin | `admin` | `admin1234` |
| editor | `editor` | `demo1234` |
| operations | `operations` | `demo1234` |
| customer | `customer` | `demo1234` |

공개 배포 전에는 반드시 비밀번호와 `DJANGO_SECRET_KEY`를 변경하세요.

## 로컬 개발

### Backend

로컬 Python 3.9 이상에서 동작하며, 운영 컨테이너는 Python 3.12를 사용합니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r apps/backend/requirements-dev.txt
cd apps/backend
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

### Storefront

```bash
cd apps/storefront
npm install
npm run dev
```

### Review app

```bash
source .venv/bin/activate
pip install -r apps/review_app/requirements.txt
cd apps/review_app
API_BASE_URL=http://localhost:8000 streamlit run streamlit_app.py
```

Windows에서는 가상환경 활성화만 `.venv\Scripts\activate`로 바꾸면 됩니다.

## 주요 기능

- 카테고리/검색/정렬 상품 목록, 상세 이미지·영상, 옵션·재고
- 세션 기반 장바구니, 수량 변경, checkout stub, 주문 내역
- 로그인과 역할 기반 관리자/미디어 API
- HomePage, CategoryLandingPage, PromoPage의 블록 편집
- 15개 CMS 블록: Hero, 제목, RichText, 이미지, 상품그리드, 카테고리탭, 프로모션, 업로드 영상, YouTube, 리뷰, FAQ, SNS, 여백, 2열, CTA
- 이미지/비디오 MIME·확장자·20MB 제한과 이미지 WebP 썸네일
- OpenAPI 스키마와 Swagger UI
- Streamlit 실데이터 조회 및 백엔드 미접속 시 seed fallback

## 테스트

```bash
cd apps/backend
../../.venv/bin/pytest

cd ../storefront
npm run lint
npm run build
```

Playwright는 백엔드와 프런트 서버를 켠 뒤 실행합니다.

```bash
cd apps/storefront
npx playwright install chromium
npm run test:e2e
```

관리자 UI 시나리오는 `E2E_ADMIN=1 npm run test:e2e`로 포함해 실행합니다.

## Streamlit Community Cloud 배포

1. 이 저장소를 GitHub에 push합니다.
2. Community Cloud에서 저장소와 main 브랜치를 선택합니다.
3. 앱 파일을 `apps/review_app/streamlit_app.py`로 지정합니다.
4. Secrets에 `API_BASE_URL`, `STORE_URL`, `ADMIN_URL`, `APP_VERSION`을 등록합니다.
5. main 브랜치 push 후 자동 재배포되는지 상태 탭에서 버전을 확인합니다.

백엔드가 공개되지 않은 리뷰 환경에서도 앱에 포함된 `seed_data.json`으로 화면을 검토할 수 있습니다.

## S3 호환 저장소 전환

`.env` 또는 배포 환경에 다음 값을 설정하고 backend를 재시작합니다.

```dotenv
USE_S3=true
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_STORAGE_BUCKET_NAME=...
AWS_S3_ENDPOINT_URL=https://s3.ap-northeast-2.amazonaws.com
AWS_S3_REGION_NAME=ap-northeast-2
```

`django-storages`의 `S3Storage`가 기본 파일 저장소로 바뀝니다. 운영에서는 버킷 CORS, 최소 권한 IAM, 수명주기/백업, 별도 미디어 도메인을 함께 설정하세요.

## 결제 모듈 교체 지점

`apps/backend/apps/orders/services.py`의 `PaymentGateway`를 구현하는 실제 PG 클래스를 추가하고 `CheckoutView`의 `StubPaymentGateway` 주입을 바꾸면 됩니다. 실제 PG에서는 승인 요청의 idempotency key, 웹훅 서명 검증, 승인/취소 트랜잭션, 결제금액 재검증을 추가해야 합니다.

## File Tree

```text
.
├── apps
│   ├── backend
│   │   ├── apps/{accounts,catalog,cms,common,mediahub,orders}
│   │   ├── config/settings/{base,dev,prod}.py
│   │   ├── templates/cms
│   │   ├── tests
│   │   ├── Dockerfile
│   │   └── manage.py
│   ├── storefront
│   │   ├── src/{app,components,lib,pages}
│   │   ├── tests/e2e
│   │   └── Dockerfile
│   └── review_app
│       ├── pages
│       ├── seed_data.json
│       ├── streamlit_app.py
│       └── Dockerfile
├── docs
│   ├── admin-guide.md
│   ├── api.md
│   └── developer-setup.md
├── infra/{backend,nginx}
├── .github/workflows/ci.yml
├── .env.example
└── docker-compose.yml
```

## 실행 방법 체크리스트

- [ ] `migrate` 후 `seed_demo`가 성공한다.
- [ ] `/api/health`가 `status: ok`를 반환한다.
- [ ] 스토어 홈에서 CMS Hero와 상품그리드가 보인다.
- [ ] 상품 옵션 선택 → 장바구니 → checkout stub 주문이 완료된다.
- [ ] 관리자에서 홈을 수정하고 Preview/Publish/Revision 복원을 확인한다.
- [ ] 리뷰 앱이 API 또는 fallback 데이터를 표시한다.
- [ ] `pytest`, `npm run lint`, `npm run build`, Playwright가 통과한다.

## 남은 확장 포인트

- 실제 PG/배송사/이메일·알림톡, 쿠폰·포인트·세금계산
- 주문/재고 이벤트 로그와 웹훅 재처리
- 검색 엔진, 추천, 다국어, 접근성 심화 점검
- 미디어 악성코드 검사와 비디오 트랜스코딩
- 운영용 CDN/WAF/관측성 및 백업 복구 훈련

상세 운영법은 [관리자 가이드](docs/admin-guide.md), [개발자 설정](docs/developer-setup.md), [API 문서](docs/api.md)를 참고하세요.

