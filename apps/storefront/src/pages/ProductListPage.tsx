import { Search, SlidersHorizontal } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Breadcrumb } from "../components/Breadcrumb";
import { EmptyState } from "../components/EmptyState";
import { ErrorState } from "../components/ErrorState";
import { ProductCard } from "../components/ProductCard";
import { catalogApi } from "../lib/api";
import type { Category, Product } from "../types";

export function ProductListPage() {
  const [params, setParams] = useSearchParams();
  const [products, setProducts] = useState<Product[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [failed, setFailed] = useState(false);
  const category = params.get("category") || "";
  const ordering = params.get("ordering") || "-created_at";
  const search = params.get("search") || "";
  const load = () => {
    setFailed(false);
    void Promise.all([catalogApi.products(params.toString()), catalogApi.categories()])
      .then(([productData, categoryData]) => { setProducts(productData.results); setCategories(categoryData); })
      .catch(() => setFailed(true));
  };
  useEffect(load, [params]);
  const submitSearch = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const next = new URLSearchParams(params);
    const query = String(form.get("search") || "");
    if (query) next.set("search", query);
    else next.delete("search");
    setParams(next);
  };
  return (
    <div className="shell page-space">
      <Breadcrumb items={[{ label: "전체상품" }]} />
      <header className="listing-header"><div><small>SHOP ALL</small><h1>오래 곁에 둘 물건</h1><p>반려동물과 사람 모두에게 편안한 쓰임을 생각했습니다.</p></div><form onSubmit={submitSearch}><Search size={18} /><input name="search" defaultValue={search} placeholder="상품 검색" /></form></header>
      <div className="filter-bar">
        <div className="category-filter"><button className={!category ? "active" : ""} onClick={() => setParams({})}>전체</button>{categories.map((item) => <button key={item.slug} className={category === item.slug ? "active" : ""} onClick={() => { const next = new URLSearchParams(params); next.set("category", item.slug); setParams(next); }}>{item.name}<span>{item.product_count}</span></button>)}</div>
        <label><SlidersHorizontal size={17} /><select value={ordering} onChange={(event) => { const next = new URLSearchParams(params); next.set("ordering", event.target.value); setParams(next); }}><option value="-created_at">신상품순</option><option value="price">낮은 가격순</option><option value="-price">높은 가격순</option><option value="name">이름순</option></select></label>
      </div>
      {failed ? <ErrorState onRetry={load} /> : products.length ? <div className="product-grid listing-grid">{products.map((product) => <ProductCard key={product.id} product={product} />)}</div> : <EmptyState title="조건에 맞는 상품이 없어요" text="다른 카테고리나 검색어를 살펴보세요." />}
    </div>
  );
}
