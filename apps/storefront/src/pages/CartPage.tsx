import { Minus, Plus, Trash2 } from "lucide-react";
import { Link } from "react-router-dom";
import { useCart } from "../app/CartContext";
import { Breadcrumb } from "../components/Breadcrumb";
import { EmptyState } from "../components/EmptyState";
import { money } from "../lib/api";

export function CartPage() {
  const { cart, update, remove } = useCart();
  const shipping = (cart?.total_amount || 0) >= 70000 || !cart?.items.length ? 0 : 3000;
  return (
    <div className="shell page-space narrow-page">
      <Breadcrumb items={[{ label: "장바구니" }]} /><header className="page-heading"><small>YOUR BAG</small><h1>장바구니</h1></header>
      {!cart?.items.length ? <><EmptyState title="장바구니가 비어 있어요" text="오래 곁에 둘 물건을 천천히 둘러보세요." /><Link className="button centered" to="/products">상품 보러 가기</Link></> :
      <div className="cart-layout"><section className="cart-items">{cart.items.map((item) => <article key={item.id}><Link to={`/products/${item.product.slug}`} className="cart-image">{item.product.image ? <img src={item.product.image} alt="" /> : <div className="image-placeholder">P</div>}</Link><div className="cart-copy"><small>{item.variant.name}</small><h3>{item.product.name}</h3><strong>{money(item.variant.selling_price)}</strong><div className="quantity small"><button onClick={() => void update(item.id, Math.max(1, item.quantity - 1))}><Minus size={14} /></button><span>{item.quantity}</span><button onClick={() => void update(item.id, item.quantity + 1)}><Plus size={14} /></button></div></div><button className="remove" onClick={() => void remove(item.id)}><Trash2 size={18} /></button></article>)}</section>
      <aside className="order-summary"><h2>주문 요약</h2><p><span>상품 금액</span><b>{money(cart.total_amount)}</b></p><p><span>배송비</span><b>{shipping ? money(shipping) : "무료"}</b></p><div><span>총 결제 금액</span><strong>{money(cart.total_amount + shipping)}</strong></div><Link className="button" to="/checkout">주문하기</Link><small>결제 버튼은 데모 결제 스텁으로 연결됩니다.</small></aside></div>}
    </div>
  );
}

