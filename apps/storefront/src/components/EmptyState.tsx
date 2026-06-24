export function EmptyState({ title, text }: { title: string; text: string }) {
  return <div className="state-box"><span>○</span><h2>{title}</h2><p>{text}</p></div>;
}

