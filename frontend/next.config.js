/** @type {import('next').NextConfig} */
const nextConfig = {
  images: {
    domains: ['localhost', 'example.com'], // Add your image domains here
  },
  // Use standalone output for better runtime compilation
  // Skip static export which causes issues with useSearchParams
  experimental: {
    isrMemoryCacheSize: 0,
  },
  typescript: {
    ignoreBuildErrors: true,
  },
  eslint: {
    ignoreDuringBuilds: true,
  },
}

module.exports = nextConfig