import { ArrowRight, Instagram, Play } from "lucide-react";
import { Link } from "react-router-dom";
import type { CmsBlock } from "../types";
import { ProductGrid } from "./ProductGrid";

type ImageValue = { url?: string; title?: string };
type CategoryValue = { name?: string; slug?: string };

const imageUrl = (value: unknown) => (value as ImageValue | null)?.url || "";

export function CmsRenderer({ blocks }: { blocks: CmsBlock[] }) {
  return <>{blocks.map((block, index) => <Block key={block.id || `${block.type}-${index}`} block={block} />)}</>;
}

function Block({ block }: { block: CmsBlock }) {
  const value = (typeof block.value === "object" ? block.value : {}) as Record<string, unknown>;
  switch (block.type) {
    case "hero_banner":
      return (
        <section className="hero-section">
          <div className="hero-media">{imageUrl(value.image) && <img src={imageUrl(value.image)} alt="" />}</div>
          <div className="hero-copy shell"><small>{String(value.eyebrow || "")}</small><h1>{String(value.title || "")}</h1><p>{String(value.subtitle || "")}</p>
            {Boolean(value.button_url) && <a className="button" href={String(value.button_url)}>{String(value.button_label || "자세히 보기")} <ArrowRight size={17} /></a>}
          </div>
          <span className="hero-note">GOOD DAYS<br />WITH PAWS</span>
        </section>
      );
    case "section_title":
      return <header className={`section-title shell ${value.align === "center" ? "center" : ""}`}><small>PAW & CO.</small><h2>{String(value.title || "")}</h2><p>{String(value.subtitle || "")}</p></header>;
    case "product_grid": {
      const category = value.category as CategoryValue | null;
      return <section className="shell cms-section">{Boolean(value.title) && <h2>{String(value.title)}</h2>}<ProductGrid category={category?.slug} bestOnly={Boolean(value.best_only)} limit={Number(value.limit || 4)} /></section>;
    }
    case "category_tabs": {
      const categories = (value.categories || []) as CategoryValue[];
      return <nav className="category-ribbon shell">{categories.map((category, index) => <Link key={category.slug} to={`/products?category=${category.slug}`}><b>0{index + 1}</b><span>{category.name}</span><ArrowRight size={16} /></Link>)}</nav>;
    }
    case "promo_card":
      return <section className="promo shell"><div className="promo-copy"><small>{String(value.badge || "SPECIAL")}</small><h2>{String(value.title || "")}</h2><p>{String(value.text || "")}</p>{Boolean(value.link_url) && <a href={String(value.link_url)}>프로모션 보기 <ArrowRight size={17} /></a>}</div>{imageUrl(value.image) && <img src={imageUrl(value.image)} alt="" />}</section>;
    case "review_gallery": {
      const reviews = (value.reviews || []) as Record<string, unknown>[];
      return <section className="review-section"><div className="shell"><header className="section-title light"><small>REAL STORIES</small><h2>{String(value.title || "포토 리뷰")}</h2></header><div className="review-grid">{reviews.map((review, index) => <article key={index}>{imageUrl(review.image) && <img src={imageUrl(review.image)} alt="" />}<div><span>{"★".repeat(Number(review.rating || 5))}</span><p>{String(review.text || "")}</p><small>{String(review.author || "")}</small></div></article>)}</div></div></section>;
    }
    case "faq_accordion": {
      const items = (value.items || []) as Record<string, unknown>[];
      return <section className="faq shell" id="faq"><header><small>HELP</small><h2>{String(value.title || "")}</h2></header><div>{items.map((item, index) => <details key={index}><summary><b>Q</b>{String(item.question || "")}<span>＋</span></summary><p>{String(item.answer || "")}</p></details>)}</div></section>;
    }
    case "instagram_links": {
      const links = (value.links || []) as Record<string, unknown>[];
      return <section className="social shell"><Instagram size={30} /><h2>{String(value.title || "Instagram")}</h2><p>{String(value.handle || "")}</p>{links.map((link, index) => <a key={index} href={String(link.url)}>{String(link.label)} <ArrowRight size={16} /></a>)}</section>;
    }
    case "rich_text":
      return <section className="rich-text shell" dangerouslySetInnerHTML={{ __html: String(block.value) }} />;
    case "image":
      return <figure className="cms-image shell"><img src={imageUrl(value.image)} alt={String(value.caption || "")} /><figcaption>{String(value.caption || "")}</figcaption></figure>;
    case "video_file": {
      const video = value.video as { url?: string };
      return <figure className="cms-video shell"><video controls playsInline src={video?.url} /><figcaption>{String(value.caption || "")}</figcaption></figure>;
    }
    case "youtube_embed": {
      const video = value.video as { url?: string } | string;
      const url = typeof video === "string" ? video : video?.url;
      return <section className="cms-video shell"><a className="video-placeholder" href={url} target="_blank" rel="noreferrer"><Play size={42} />YouTube에서 보기</a></section>;
    }
    case "spacer":
      return <div className={`spacer ${String(value.size || "md")}`} />;
    case "cta_button":
      return <div className={`cta shell ${String(value.align || "center")}`}><a className={`button ${String(value.style || "primary")}`} href={String(value.url || "#")}>{String(value.label || "자세히 보기")}</a></div>;
    case "two_column": {
      const columns = [value.left, value.right] as CmsBlock[][];
      return <section className={`two-column shell ratio-${String(value.ratio || "1-1")}`}>{columns.map((column, index) => <div key={index}><CmsRenderer blocks={column || []} /></div>)}</section>;
    }
    default:
      return null;
  }
}
