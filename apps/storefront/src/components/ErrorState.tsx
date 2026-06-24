export function ErrorState({ onRetry }: { onRetry?: () => void }) {
  return <div className="state-box error"><span>!</span><h2>잠시 연결이 고르지 않아요</h2><p>백엔드가 실행 중인지 확인한 뒤 다시 시도해 주세요.</p>{onRetry && <button className="button secondary" onClick={onRetry}>다시 시도</button>}</div>;
}

