import { NextRequest, NextResponse } from "next/server";
export const dynamic = "force-dynamic";

export async function GET(request: NextRequest) {
  const base = (process.env.BACKEND_INTERNAL_URL || process.env.NEXT_PUBLIC_API_BASE || "http://127.0.0.1:8000").replace(/\/$/, "");
  const authorization = request.headers.get("authorization");
  if (!authorization) return NextResponse.json({ detail: "Authentication required" }, { status: 401 });
  const id = request.nextUrl.searchParams.get("user_id");
  if (!id) return NextResponse.json({ detail: "user_id required" }, { status: 400 });
  try {
    const response = await fetch(`${base}/api/rewards/user/${encodeURIComponent(id!)}`, {
      method: "GET",
      headers: { authorization, "content-type": "application/json" },
      cache: "no-store",
    });
    return NextResponse.json(await response.json(), { status: response.status });
  } catch {
    return NextResponse.json({ detail: "Backend unavailable" }, { status: 502 });
  }
}
