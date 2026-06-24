import { Heart, Menu, Search, ShoppingBag, UserRound } from "lucide-react";
import { Link, NavLink } from "react-router-dom";
import { useCart } from "../app/CartContext";

export function Header() {
  const { cart } = useCart();
  return (
    <>
      <div className="announcement">신규 회원 첫 구매 10% · 7만원 이상 무료배송</div>
      <header className="site-header shell">
        <Link to="/" className="brand" aria-label="포우앤코 홈">
          <span className="brand-mark">P</span><span>PAW & CO.</span>
        </Link>
        <nav className="desktop-nav" aria-label="주 메뉴">
          <NavLink to="/products">전체상품</NavLink>
          <NavLink to="/products?category=apparel">의류</NavLink>
          <NavLink to="/products?category=drinkware">컵·텀블러</NavLink>
          <NavLink to="/products?category=bags">가방</NavLink>
          <NavLink to="/products?category=treats">수제간식</NavLink>
        </nav>
        <div className="header-actions">
          <Link to="/products" aria-label="검색"><Search size={21} /></Link>
          <Link to="/login" aria-label="로그인"><UserRound size={21} /></Link>
          <Link to="/orders" aria-label="관심상품"><Heart size={21} /></Link>
          <Link to="/cart" className="cart-link" aria-label={`장바구니 ${cart?.total_quantity || 0}개`}>
            <ShoppingBag size={21} />{Boolean(cart?.total_quantity) && <b>{cart?.total_quantity}</b>}
          </Link>
          <button className="mobile-menu" aria-label="메뉴"><Menu size={23} /></button>
        </div>
      </header>
    </>
  );
}

