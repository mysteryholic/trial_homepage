import { useEffect, useState } from "react";
import { CmsRenderer } from "../components/CmsRenderer";
import { ErrorState } from "../components/ErrorState";
import { cmsApi } from "../lib/api";
import type { CmsPage } from "../types";

export function HomePage() {
  const [page, setPage] = useState<CmsPage | null>(null);
  const [failed, setFailed] = useState(false);
  const load = () => {
    setFailed(false);
    void cmsApi.page("home").then(setPage).catch(() => setFailed(true));
  };
  useEffect(load, []);
  if (failed) return <div className="shell page-space"><ErrorState onRetry={load} /></div>;
  if (!page) return <div className="page-loader"><span>PAW & CO.</span></div>;
  return <CmsRenderer blocks={page.body} />;
}

