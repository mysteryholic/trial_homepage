import { FormEvent, useState } from "react";
import { Link } from "react-router-dom";
import { useCart } from "../app/CartContext";
import { Breadcrumb } from "../components/Breadcrumb";
import { api, money } from "../lib/api";

interface OrderResult { order_no: string; status: string; total_amount: number; payment_reference: string }

export function CheckoutPage() {
  const { cart, refresh } = useCart();
  const [order, setOrder] = useState<OrderResult | null>(null);
  const [error, setError] = useState("");
  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault(); setError("");
    const data = Object.fromEntries(new FormData(event.currentTarget));
    try { const result = await api<OrderResult>("/api/checkout", { method: "POST", body: JSON.stringify(data) }); setOrder(result); await refresh(); }
    catch { setError("주문 정보를 확인해 주세요."); }
  };
  if (order) return <div className="shell page-space success-page"><span>✓</span><small>ORDER COMPLETE</small><h1>주문이 완료되었습니다</h1><p>주문번호 <b>{order.order_no}</b></p><p>데모 결제 승인: {order.payment_reference}</p><Link className="button" to="/products">쇼핑 계속하기</Link></div>;
  return <div className="shell page-space narrow-page"><Breadcrumb items={[{ label: "장바구니", to: "/cart" }, { label: "주문/결제" }]} /><header className="page-heading"><small>CHECKOUT</small><h1>주문/결제</h1></header><div className="checkout-layout"><form className="checkout-form" onSubmit={(event) => void submit(event)}><h2>배송 정보</h2><label>받는 분<input name="customer_name" required /></label><label>이메일<input name="customer_email" type="email" required /></label><label>연락처<input name="customer_phone" required placeholder="010-0000-0000" /></label><div className="postal"><label>우편번호<input name="postal_code" required /></label></div><label>주소<input name="address1" required /></label><label>상세 주소<input name="address2" /></label><h2>결제 수단</h2><label className="payment-stub"><input type="radio" checked readOnly /> 데모 결제 <small>실제 금액은 청구되지 않습니다.</small></label>{error && <p className="form-error">{error}</p>}<button className="button" disabled={!cart?.items.length}>{money(cart?.total_amount || 0)} 결제하기</button></form><aside className="checkout-items"><h2>주문 상품</h2>{cart?.items.map((item) => <p key={item.id}><span>{item.product.name}<small>{item.variant.name} · {item.quantity}개</small></span><b>{money(item.line_total)}</b></p>)}<div><span>합계</span><strong>{money(cart?.total_amount || 0)}</strong></div></aside></div></div>;
}

