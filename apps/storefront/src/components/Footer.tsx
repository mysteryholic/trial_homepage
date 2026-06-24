import { Link } from "react-router-dom";

export function Footer() {
  return (
    <footer className="footer">
      <div className="shell footer-grid">
        <div><div className="footer-brand">PAW & CO.</div><p>사람과 반려동물이 오래 곁에 둘 수 있는 물건을 만듭니다.</p></div>
        <div><strong>고객센터</strong><p>02-0000-0000<br />평일 10:00–17:00<br />점심 12:30–13:30</p></div>
        <div><strong>도움말</strong><p><Link to="/orders">주문 조회</Link><br /><a href="#faq">자주 묻는 질문</a><br /><a href="mailto:hello@example.com">문의하기</a></p></div>
        <div><strong>소식</strong><p><a href="https://instagram.com">Instagram</a><br /><a href="https://youtube.com">YouTube</a></p></div>
      </div>
      <div className="shell business">데모 웹샵 · 실제 판매 사이트가 아닙니다. © 2026 PAW & CO.</div>
    </footer>
  );
}

