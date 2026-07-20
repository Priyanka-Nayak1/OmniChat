import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

export function middleware(request: NextRequest) {
  const token = request.cookies.get("access_token")?.value;
  const { pathname } = request.nextUrl;

  const isAuthPage = pathname === "/signin" || pathname === "/signup";
  const isProtected = pathname.startsWith("/rag") || pathname.startsWith("/chat");

  if (isProtected && !token) {
    return NextResponse.redirect(new URL("/signin", request.url));
  }

  if (isAuthPage && token) {
    return NextResponse.redirect(new URL("/rag", request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/rag/:path*", "/chat/:path*", "/signin", "/signup"],
};
