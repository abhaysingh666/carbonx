/** @type {import('next').NextConfig} */
const nextConfig = {
  output: "standalone",
  async rewrites() {
    return [{
      source: "/api/backend/:path*",
      destination: `${process.env.BACKEND_INTERNAL_URL || process.env.NEXT_PUBLIC_API_BASE || "http://127.0.0.1:8000"}/:path*`,
    }];
  },
};
export default nextConfig;
