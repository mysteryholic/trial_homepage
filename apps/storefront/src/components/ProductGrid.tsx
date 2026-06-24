import { useEffect, useState } from "react";
import { catalogApi } from "../lib/api";
import type { Product } from "../types";
import { ProductCard } from "./ProductCard";

export function ProductGrid({ category, bestOnly, limit = 4 }: { category?: string; bestOnly?: boolean; limit?: number }) {
  const [products, setProducts] = useState<Product[]>([]);
  useEffect(() => {
    const query = new URLSearchParams();
    if (category) query.set("category", category);
    if (bestOnly) query.set("best", "true");
    query.set("page_size", String(limit));
    void catalogApi.products(query.toString()).then((data) => setProducts(data.results.slice(0, limit)));
  }, [category, bestOnly, limit]);
  return <div className="product-grid">{products.map((product) => <ProductCard key={product.id} product={product} />)}</div>;
}
