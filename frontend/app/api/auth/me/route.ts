import { NextResponse } from "next/server";
import { cookies } from "next/headers";
import { API_BASE } from "@/lib/server-api";

export async function GET() {
  const store = await cookies();
  const token = store.get("token")?.value;
  if (!token) {
    return NextResponse.json({ detail: "Not authenticated" }, { status: 401 });
  }
  const res = await fetch(`${API_BASE}/api/auth/me`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) {
    return NextResponse.json({ detail: "Not authenticated" }, { status: 401 });
  }
  const user = await res.json();
  return NextResponse.json(user);
}
