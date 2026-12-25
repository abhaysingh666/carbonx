import { NextRequest, NextResponse } from "next/server";
export const dynamic = "force-dynamic";

export async function POST(request: NextRequest) {
  const base = (process.env.BACKEND_INTERNAL_URL || process.env.NEXT_PUBLIC_API_BASE || "http://127.0.0.1:8000").replace(/\/$/, "");
  const authorization = request.headers.get("authorization");
  if (!authorization) return NextResponse.json({ detail: "Authentication required" }, { status: 401 });
  
  try {
    const response = await fetch(`${base}/api/rewards/update`, {
      method: "POST",
      headers: { authorization, "content-type": "application/json" },
      cache: "no-store", body: await request.text(),
    });
    return NextResponse.json(await response.json(), { status: response.status });
  } catch {
    return NextResponse.json({ detail: "Backend unavailable" }, { status: 502 });
  }
}
