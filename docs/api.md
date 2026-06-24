# API

개발 서버의 Swagger UI는 `/api/docs/`, OpenAPI schema는 `/api/schema/`입니다.

## 공통 규칙

- JSON 응답과 세션 쿠키를 사용합니다.
- 브라우저의 POST/PATCH/DELETE 요청은 먼저 `/api/auth/csrf`에서 토큰을 받고 `X-CSRFToken` 헤더로 전송합니다.
- 목록 API는 기본 page size 12입니다.
- 오류 형식:

```json
{
  "error": {
    "status": 400,
    "code": "invalid",
    "message": "요청을 처리할 수 없습니다.",
    "details": {
      "field": ["검증 메시지"]
    }
  }
}
```

## Endpoint

| Method | Path | 권한 | 설명 |
|---|---|---|---|
| GET | `/api/health` | 공개 | 상태 확인 |
| GET | `/api/auth/csrf` | 공개 | CSRF cookie/token |
| POST | `/api/auth/login` | 공개 | 세션 로그인 |
| POST | `/api/auth/logout` | 로그인 | 세션 로그아웃 |
| GET | `/api/auth/me` | 로그인 | 현재 사용자/역할 |
| GET | `/api/catalog/categories` | 공개 | 카테고리 |
| GET | `/api/catalog/products` | 공개 | 상품 목록 |
| GET | `/api/catalog/products/{slug}` | 공개 | 상품 상세 |
| GET/POST/DELETE | `/api/catalog/wishlist` | 로그인 | 관심상품 |
| GET | `/api/cart` | 공개 | 세션/사용자 장바구니 |
| POST | `/api/cart/items` | 공개 | 상품 옵션 담기 |
| PATCH/DELETE | `/api/cart/items/{id}` | 공개 | 수량 변경/삭제 |
| POST | `/api/checkout` | 공개 | stub 결제 주문 생성 |
| GET | `/api/orders` | 로그인 | 본인 주문 |
| POST | `/api/media/upload` | editor/operations | 미디어 업로드 |
| GET | `/api/cms/pages/{slug}` | 공개 | 발행 CMS 페이지 JSON |
| GET | `/api/schema/` | 공개 | OpenAPI |
| GET | `/api/docs/` | 공개 | Swagger UI |

## 상품 필터

`/api/catalog/products` query:

- `category=apparel`
- `search=산책`
- `best=true`
- `featured=true`
- `ordering=price`, `-price`, `name`, `-created_at`

## 장바구니 예시

```json
POST /api/cart/items
{
  "variant_id": 1,
  "quantity": 2
}
```

## checkout 예시

```json
POST /api/checkout
{
  "customer_name": "테스터",
  "customer_email": "tester@example.com",
  "customer_phone": "010-0000-0000",
  "postal_code": "00000",
  "address1": "서울시 테스트로 1",
  "address2": "101호"
}
```

응답의 `payment_reference`가 `stub_`으로 시작하면 데모 결제 승인입니다.
