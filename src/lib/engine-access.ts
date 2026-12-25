import { timingSafeEqual } from "crypto";
import { NextRequest, NextResponse } from "next/server";

// Engine endpoints can spend from a server wallet. Enable them only for
// trusted server-to-server callers with a separately configured token.
export function rejectUnauthorizedEngineRequest(request: NextRequest) {
  const token = process.env.ENGINE_API_TOKEN;
  const supplied = request.headers.get("authorization") || "";
  const expected = token ? `Bearer ${token}` : "";
  const a = Buffer.from(supplied);
  const b = Buffer.from(expected);
  if (!token || a.length !== b.length || !timingSafeEqual(a, b)) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }
  return null;
}
