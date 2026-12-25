import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  typedRoutes: true,          // <Link href> and router.push are checked against the real routes
};

export default nextConfig;
