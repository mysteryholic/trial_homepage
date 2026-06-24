import { ChevronDown, Heart, Minus, Plus, ShieldCheck, Truck } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useCart } from "../app/CartContext";
import { Breadcrumb } from "../components/Breadcrumb";
import { ErrorState } from "../components/ErrorState";
import { ProductGrid } from "../components/ProductGrid";
import { api, catalogApi, money } from "../lib/api";
import type { Product } from "../types";

export function ProductDetailPage() {
  const { slug = "" } = useParams();
  const navigate = useNavigate();
  const { add } = useCart();
  const [product, setProduct] = useState<Product | null>(null);
  const [selectedVariant, setSelectedVariant] = useState<number>(0);
  const [selectedMedia, setSelectedMedia] = useState(0);
  const [quantity, setQuantity] = useState(1);
  const [wishlisted, setWishlisted] = useState(false);
  const [failed, setFailed] = useState(false);
  useEffect(() => { setFailed(false); void catalogApi.product(slug).then((data) => { setProduct(data); setSelectedVariant(data.variants?.[0]?.id || 0); }).catch(() => setFailed(true)); }, [slug]);
  const variant = useMemo(() => product?.variants?.find((item) => item.id === selectedVariant), [product, selectedVariant]);
  if (failed) return <div className="shell page-space"><ErrorState /></div>;
  if (!product) return <div className="page-loader"><span>상품을 준비하고 있어요</span></div>;
  const media = product.media?.[selectedMedia] || product.primary_image;
  const addToCart = async (goCheckout = false) => {
    if (!selectedVariant) return;
    await add(selectedVariant, quantity);
    navigate(goCheckout ? "/checkout" : "/cart");
  };
  const addWishlist = async () => {
    try {
      await api("/api/catalog/wishlist", {
        method: "POST",
        body: JSON.stringify({ product_slug: product.slug }),
      });
      setWishlisted(true);
    } catch {
      navigate("/login");
    }
  };
  return (
    <div className="shell page-space">
      <Breadcrumb items={[{ label: product.category.name, to: `/products?category=${product.category.slug}` }, { label: product.name }]} />
      <div className="product-detail">
        <div className="gallery">
          <div className="gallery-main">{media?.media_type === "youtube" ? <a href={media.youtube_url}>YouTube 영상 보기</a> : media?.media_type === "video" ? <video controls src={media.url || ""} /> : media?.url ? <img src={media.url} alt={media.alt_text || product.name} /> : <div className="image-placeholder">PAW & CO.</div>}</div>
          <div className="gallery-thumbs">{product.media?.map((item, index) => <button key={item.id} className={index === selectedMedia ? "active" : ""} onClick={() => setSelectedMedia(index)}>{item.url ? <img src={item.url} alt="" /> : <span>VIDEO</span>}</button>)}</div>
        </div>
        <section className="product-info">
          <small>{product.category.name} · {product.is_best ? "BEST" : "PAW & CO."}</small><h1>{product.name}</h1><p className="lead">{product.short_description}</p>
          <div className="detail-price"><strong>{money(variant?.selling_price || product.price)}</strong>{product.compare_at_price && <del>{money(product.compare_at_price)}</del>}</div>
          {product.product_type === "custom" && <div className="custom-note"><b>커스텀 제작 안내</b><p>주문 후 이메일로 사진과 문구를 보내 주세요. 제작 전 시안을 확인해 드립니다.</p></div>}
          <label className="option-select">옵션 <span><select value={selectedVariant} onChange={(event) => setSelectedVariant(Number(event.target.value))}>{product.variants?.map((item) => <option key={item.id} value={item.id}>{item.name} · 재고 {item.stock_qty}</option>)}</select><ChevronDown size={18} /></span></label>
          <div className="purchase-row"><div className="quantity"><button onClick={() => setQuantity(Math.max(1, quantity - 1))}><Minus size={16} /></button><span>{quantity}</span><button onClick={() => setQuantity(Math.min(variant?.stock_qty || 1, quantity + 1))}><Plus size={16} /></button></div><button className={`icon-button large ${wishlisted ? "active" : ""}`} aria-label="관심상품 추가" onClick={() => void addWishlist()}><Heart fill={wishlisted ? "currentColor" : "none"} /></button></div>
          <div className="purchase-actions"><button className="button secondary" onClick={() => void addToCart()}>장바구니</button><button className="button" onClick={() => void addToCart(true)}>바로 구매</button></div>
          <div className="service-notes"><p><Truck /> 영업일 기준 2–4일 이내 출고</p><p><ShieldCheck /> 수령 후 7일 이내 교환·반품 접수</p></div>
          <details open><summary>상품 설명 <ChevronDown /></summary><p>{product.description}</p></details><details><summary>배송 및 교환 안내 <ChevronDown /></summary><p>커스텀 제작 상품은 단순 변심 교환이 어렵습니다. 문의 후 접수해 주세요.</p></details>
        </section>
      </div>
      <section className="recommend"><header className="section-title"><small>YOU MAY ALSO LIKE</small><h2>함께 보면 좋은 상품</h2></header><ProductGrid category={product.category.slug} limit={4} /><Link to="/products" className="text-link">전체 상품 보기 →</Link></section>
    </div>
  );
}
