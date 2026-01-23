import type { Metadata } from 'next'
import { Playfair_Display } from 'next/font/google'
import '../styles/globals.css'
import Navbar from '@/components/Navbar'
import Providers from './providers'

const playfair = Playfair_Display({
  subsets: ['latin'],
  weight: ['400', '500', '600', '700'],
})

export const metadata: Metadata = {
  title: 'Sandpiper Cleaning Services',
  description: 'Quick service discovery and fast booking entry for cleaning and washing services',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className={playfair.className}>
        <Providers>
          <Navbar />
          <main className="pt-16">
            {children}
          </main>
        </Providers>
      </body>
    </html>
  )
}