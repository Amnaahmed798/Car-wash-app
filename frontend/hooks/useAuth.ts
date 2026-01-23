import { useState, useEffect } from 'react';
import { getCurrentUser, isAuthenticatedAsync } from '@/lib/auth-service';

interface AuthState {
  isAuthenticated: boolean;
  user: any | null;
  loading: boolean;
}

export const useAuth = () => {
  const [authState, setAuthState] = useState<AuthState>({
    isAuthenticated: false,
    user: null,
    loading: true,
  });

  useEffect(() => {
    const checkAuth = async () => {
      // Small delay to ensure localStorage is ready after navigation
      await new Promise(resolve => setTimeout(resolve, 100));

      if (typeof window !== 'undefined') {
        try {
          // First try the server-side verification (primary method)
          const isServerAuthenticated = await isAuthenticatedAsync();

          // If server-side auth passes, get the user and verify admin role
          if (isServerAuthenticated) {
            const user = getCurrentUser();
            const isAdmin = user?.role === 'ADMIN' || user?.role === 'admin' || user?.role === 'Admin';

            setAuthState({
              isAuthenticated: isAdmin,
              user: user,
              loading: false,
            });
            return;
          }

          // Fallback: if server-side verification fails, check localStorage only
          // This handles cases where backend is temporarily unavailable
          const token = localStorage.getItem('access_token');
          const user = getCurrentUser();

          const isLocalStorageAuth = !!token && !!user;
          const isAdmin = user?.role === 'ADMIN' || user?.role === 'admin' || user?.role === 'Admin';

          setAuthState({
            isAuthenticated: isLocalStorageAuth && isAdmin,
            user: user,
            loading: false,
          });
        } catch (error) {
          console.error('Error checking authentication:', error);
          // If there's an error with server auth, fall back to localStorage
          const token = localStorage.getItem('access_token');
          const user = getCurrentUser();

          const isLocalStorageAuth = !!token && !!user;
          const isAdmin = user?.role === 'ADMIN' || user?.role === 'admin' || user?.role === 'Admin';

          setAuthState({
            isAuthenticated: isLocalStorageAuth && isAdmin,
            user: user,
            loading: false,
          });
        }
      } else {
        setAuthState({
          isAuthenticated: false,
          user: null,
          loading: false,
        });
      }
    };

    checkAuth();

    // Listen for storage changes to update auth state across tabs
    const handleStorageChange = () => {
      checkAuth();
    };

    window.addEventListener('storage', handleStorageChange);

    return () => {
      window.removeEventListener('storage', handleStorageChange);
    };
  }, []);

  return authState;
};