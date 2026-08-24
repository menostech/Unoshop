import { NextResponse } from "next/server";
import { API_BASE } from "@/lib/server-api";

export async function POST(req: Request) {
  const { email, password } = await req.json();
  const res = await fetch(`${API_BASE}/api/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) {
    let detail = "Registration failed";
    try {
      const data = await res.json();
      if (typeof data.detail === "string") detail = data.detail;
    } catch {
      // non-JSON error body; keep generic message
    }
    return NextResponse.json({ detail }, { status: res.status });
  }
  const data = await res.json();
  const token = data.access_token as string;
  const user = data.user;
  const response = NextResponse.json({ user }, { status: 201 });
  response.cookies.set("token", token, {
    httpOnly: true,
    path: "/",
    sameSite: "lax",
    maxAge: 86400,
  });
  return response;
}
