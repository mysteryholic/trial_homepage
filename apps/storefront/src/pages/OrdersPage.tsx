import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Breadcrumb } from "../components/Breadcrumb";
import { EmptyState } from "../components/EmptyState";
import { api, money } from "../lib/api";

interface Order { id: number; order_no: string; status: string; total_amount: number; created_at: string; items: { id: number; product_name: string; option_name: string; quantity: number }[] }

export function OrdersPage() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [needsLogin, setNeedsLogin] = useState(false);
  useEffect(() => { void api<Order[]>("/api/orders").then(setOrders).catch(() => setNeedsLogin(true)); }, []);
  return <div className="shell page-space narrow-page"><Breadcrumb items={[{ label: "내 주문" }]} /><header className="page-heading"><small>MY ORDERS</small><h1>주문 내역</h1></header>{needsLogin ? <div className="state-box"><h2>로그인이 필요합니다</h2><p>주문 내역과 관심상품을 한곳에서 확인하세요.</p><Link className="button" to="/login">로그인</Link></div> : orders.length ? <div className="order-list">{orders.map((order) => <article key={order.id}><header><div><small>{new Date(order.created_at).toLocaleDateString("ko-KR")}</small><h3>{order.order_no}</h3></div><span>{order.status === "paid" ? "결제 완료" : order.status}</span></header>{order.items.map((item) => <p key={item.id}>{item.product_name} · {item.option_name} · {item.quantity}개</p>)}<strong>{money(order.total_amount)}</strong></article>)}</div> : <EmptyState title="아직 주문 내역이 없어요" text="첫 번째 다정한 물건을 찾아보세요." />}</div>;
}
