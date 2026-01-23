'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import Image from 'next/image';
import { usePathname } from 'next/navigation';
import { getCurrentUser, isAuthenticated, logout, isAuthenticatedAsync } from '@/lib/auth-service';

const Navbar = () => {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [user, setUser] = useState<any>(null);
  const [loading, setLoading] = useState(true); // Add loading state
  const pathname = usePathname();

  useEffect(() => {
    const checkAuthStatus = async () => {
      // Use the async version to validate the token with the backend
      const authenticated = await isAuthenticatedAsync();
      setIsLoggedIn(authenticated);

      if (authenticated) {
        // If token is valid, get the user data
        const currentUser = getCurrentUser();
        setUser(currentUser);
      } else {
        // If token is invalid or doesn't exist, clear user data
        setUser(null);
        // Also clear any stored tokens to ensure clean state
        if (typeof window !== 'undefined' && window.localStorage) {
          window.localStorage.removeItem('access_token');
          window.localStorage.removeItem('refresh_token');
          window.localStorage.removeItem('user');
        }
      }
      setLoading(false); // Set loading to false after auth check
    };

    checkAuthStatus();

    // Listen for storage changes (in case login/logout happens from another tab)
    const handleStorageChange = () => {
      checkAuthStatus();
    };

    window.addEventListener('storage', handleStorageChange);
    return () => window.removeEventListener('storage', handleStorageChange);
  }, [pathname]);

  const handleLogout = () => {
    logout();
    setIsLoggedIn(false);
    setUser(null);
  };

  // Don't show auth links on auth pages
const currentPath = usePathname();
const isAuthPage = currentPath ? currentPath.startsWith('/login') || currentPath.startsWith('/register') : false;


  return (
    <nav className="bg-white shadow-md fixed top-0 left-0 right-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Left - Logo */}
          <div className="flex items-center">
            <Link href="/" className="flex items-center">
              <Image
                src="/images/sandpiperlogo.png"
                alt="Sandpiper Car Wash Logo"
                width={300}
                height={70}
                className="h-16 w-auto"
              />
            </Link>
          </div>

          {/* Center - Navigation Links */}
          <div className="hidden sm:ml-6 sm:flex sm:space-x-8">
            {/* Removed Home, Customize, and Book links as requested */}
          </div>

          {/* Right - Auth Links */}
          <div className="flex items-center">
            {loading ? (
              // Show nothing while loading to avoid flash of wrong state
              <div className="flex space-x-4">
                <Link
                  href="/login"
                  className="text-sm font-medium text-gray-700 hover:text-yellow-600"
                >
                  Sign in
                </Link>
                <Link
                  href="/register"
                  className="px-3 py-1 text-sm font-medium text-white bg-yellow-600 rounded-md hover:bg-yellow-700"
                >
                  Sign up
                </Link>
              </div>
            ) : !isAuthPage && isLoggedIn ? (
              <div className="flex items-center space-x-4">
                {user?.role === 'ADMIN' && (
                  <Link
                    href="/admin/dashboard"
                    className="text-sm font-medium text-gray-700 hover:text-yellow-600"
                  >
                    Admin
                  </Link>
                )}
                {user?.role === 'WASHER' && (
                  <Link
                    href="/washer/dashboard"
                    className="text-sm font-medium text-gray-700 hover:text-yellow-600"
                  >
                    Washer Dashboard
                  </Link>
                )}
                <div className="text-sm text-gray-700">
                  Welcome, {user?.full_name || user?.email}
                </div>
                <button
                  onClick={handleLogout}
                  className="ml-4 px-3 py-1 text-sm font-medium text-white bg-red-600 rounded-md hover:bg-red-700"
                >
                  Logout
                </button>
              </div>
            ) : !isAuthPage ? (
              <div className="flex space-x-4">
                <Link
                  href="/login"
                  className="text-sm font-medium text-gray-700 hover:text-yellow-600"
                >
                  Sign in
                </Link>
                <Link
                  href="/register"
                  className="px-3 py-1 text-sm font-medium text-white bg-yellow-600 rounded-md hover:bg-yellow-700"
                >
                  Sign up
                </Link>
              </div>
            ) : null}
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;