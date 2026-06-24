import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Breadcrumb } from "../components/Breadcrumb";
import { api } from "../lib/api";

export function LoginPage() {
  const navigate = useNavigate();
  const [error, setError] = useState("");
  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault(); setError("");
    const data = Object.fromEntries(new FormData(event.currentTarget));
    try { await api("/api/auth/login", { method: "POST", body: JSON.stringify(data) }); navigate("/orders"); }
    catch { setError("아이디 또는 비밀번호를 확인해 주세요."); }
  };
  return <div className="shell page-space auth-page"><Breadcrumb items={[{ label: "로그인" }]} /><form onSubmit={(event) => void submit(event)}><small>WELCOME BACK</small><h1>다시 만나 반가워요</h1><p>데모 고객 계정: customer / demo1234</p><label>아이디<input name="username" autoComplete="username" required /></label><label>비밀번호<input name="password" type="password" autoComplete="current-password" required /></label>{error && <p className="form-error">{error}</p>}<button className="button">로그인</button></form></div>;
}

