// Single-service deployment: `NEXT_EXPORT=1` builds a static bundle into
// frontend/out, which the FastAPI app serves from the same origin as /api.
// Plain `npm run dev` keeps the rewrite proxy so local development is unchanged.
const buildingStatic = process.env.NEXT_EXPORT === "1";

const nextConfig = {
  devIndicators: false,
  allowedDevOrigins: ["*.e2b.app"],
  ...(buildingStatic ? { output: "export" } : {}),
  async rewrites() {
    if (buildingStatic) return [];
    return [{ source: "/api/:path*", destination: `${process.env.API_INTERNAL_URL || "http://127.0.0.1:8000"}/api/:path*` }];
  },
};

export default nextConfig;
