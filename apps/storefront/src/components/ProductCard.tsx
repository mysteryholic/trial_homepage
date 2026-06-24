import { Heart, ShoppingBag } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";
import { useNavigate } from "react-router-dom";
import { useCart } from "../app/CartContext";
import { api, catalogApi, money } from "../lib/api";
import type { Product } from "../types";

export function ProductCard({ product }: { product: Product }) {
  const { add } = useCart();
  const navigate = useNavigate();
  const [wishlisted, setWishlisted] = useState(false);
  const quickAdd = async () => {
    if (product.has_options) {
      navigate(`/products/${product.slug}`);
      return;
    }
    const detail = await catalogApi.product(product.slug);
    const variant = detail.variants?.[0];
    if (variant) await add(variant.id);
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
    <article className="product-card">
      <Link to={`/products/${product.slug}`} className="product-image">
        {product.primary_image?.url ? <img src={product.primary_image.url} alt={product.primary_image.alt_text || product.name} /> : <div className="image-placeholder">PAW & CO.</div>}
        {product.is_best && <span className="badge">BEST</span>}
      </Link>
      <div className="product-card-head">
        <div><small>{product.category.name}</small><Link to={`/products/${product.slug}`}><h3>{product.name}</h3></Link></div>
        <button className={`icon-button ${wishlisted ? "active" : ""}`} aria-label="관심상품 추가" onClick={() => void addWishlist()}>
          <Heart size={19} fill={wishlisted ? "currentColor" : "none"} />
        </button>
      </div>
      <p>{product.short_description}</p>
      <div className="price-row"><strong>{money(product.price)}</strong>{product.compare_at_price && <del>{money(product.compare_at_price)}</del>}</div>
      <button className="quick-add" onClick={() => void quickAdd()}><ShoppingBag size={17} />{product.has_options ? "옵션 보기" : "바로 담기"}</button>
    </article>
  );
}
