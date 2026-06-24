import { ChevronRight } from "lucide-react";
import { Link } from "react-router-dom";

export function Breadcrumb({ items }: { items: { label: string; to?: string }[] }) {
  return <nav className="breadcrumb" aria-label="현재 위치"><Link to="/">홈</Link>{items.map((item) => <span key={item.label}><ChevronRight size={14} />{item.to ? <Link to={item.to}>{item.label}</Link> : item.label}</span>)}</nav>;
}

