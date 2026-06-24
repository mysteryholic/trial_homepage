export interface Category {
  id: number;
  name: string;
  slug: string;
  description: string;
  product_count: number;
}

export interface Media {
  id: number;
  media_type: "image" | "video" | "youtube";
  url: string | null;
  youtube_url: string;
  alt_text: string;
  is_primary: boolean;
}

export interface Variant {
  id: number;
  sku: string;
  name: string;
  options: Record<string, string>;
  stock_qty: number;
  selling_price: number;
}

export interface Product {
  id: number;
  name: string;
  slug: string;
  product_type: "standard" | "options" | "set" | "custom";
  short_description: string;
  description?: string;
  price: number;
  compare_at_price: number | null;
  is_best: boolean;
  is_featured: boolean;
  category: Category;
  primary_image: Media | null;
  has_options: boolean;
  media?: Media[];
  variants?: Variant[];
}

export interface CartItem {
  id: number;
  variant: Variant;
  product: { name: string; slug: string; image: string | null };
  quantity: number;
  line_total: number;
}

export interface Cart {
  id: number;
  items: CartItem[];
  total_amount: number;
  total_quantity: number;
}

export interface CmsBlock {
  id?: string;
  type: string;
  value: Record<string, unknown> | string;
}

export interface CmsPage {
  id: number;
  title: string;
  slug: string;
  type: string;
  body: CmsBlock[];
}

export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

