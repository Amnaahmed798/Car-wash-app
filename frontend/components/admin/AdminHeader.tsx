'use client';

import { useState } from 'react';
import { Menu, Search, Bell, User, LogOut } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Sheet, SheetContent, SheetTrigger } from '@/components/ui/sheet';
import AdminSidebar from './AdminSidebar';
import { logout } from '@/lib/auth-service';
import { useRouter } from 'next/navigation';

interface AdminHeaderProps {
  onMenuToggle?: () => void;
}

export default function AdminHeader({ onMenuToggle }: AdminHeaderProps) {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const router = useRouter();

  const handleLogout = () => {
    logout();
    router.push('/login');
  };

  return (
    <header className="bg-white border-b border-gray-200 sticky top-0 z-40">
      <div className="flex h-16 items-center justify-between px-4 lg:px-6">
        {/* Left side - Logo and mobile menu button */}
        <div className="flex items-center gap-4">
          <Sheet open={sidebarOpen} onOpenChange={setSidebarOpen}>
            <SheetTrigger asChild>
              <Button
                variant="ghost"
                size="icon"
                className="lg:hidden"
                aria-label="Toggle sidebar"
              >
                <Menu className="h-5 w-5" />
              </Button>
            </SheetTrigger>
            <SheetContent side="left" className="w-64 p-0" onOpenAutoFocus={(e) => e.preventDefault()}>
              <AdminSidebar isCollapsed={false} />
            </SheetContent>
          </Sheet>
          <Button
            variant="ghost"
            size="icon"
            onClick={onMenuToggle}
            className="hidden lg:block"
            aria-label="Toggle sidebar"
          >
            <Menu className="h-5 w-5" />
          </Button>

          <div className="flex items-center gap-2">
            <div className="h-8 w-8 rounded-lg bg-emerald-500 flex items-center justify-center">
              <span className="text-white font-bold text-sm">CW</span>
            </div>
            <h1 className="text-xl font-bold text-gray-900 hidden sm:block">Car Wash Admin</h1>
          </div>
        </div>

        {/* Center - Navigation (Desktop Only) */}
        <nav className="hidden lg:flex items-center gap-6 text-sm font-medium">
          <a href="/admin" className="text-emerald-600 font-semibold">Dashboard</a>
          <a href="/admin/users" className="text-gray-600 hover:text-gray-900 transition-colors">Users</a>
          <a href="/admin/bookings" className="text-gray-600 hover:text-gray-900 transition-colors">Bookings</a>
          <a href="/admin/services" className="text-gray-600 hover:text-gray-900 transition-colors">Services</a>
          <a href="/admin/memberships" className="text-gray-600 hover:text-gray-900 transition-colors">Memberships</a>
        </nav>

        {/* Right side - Search and user profile */}
        <div className="flex items-center gap-4">
          <div className="relative hidden md:block">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-500" />
            <Input
              type="search"
              placeholder="Search..."
              className="w-64 bg-gray-100 pl-10 pr-4 py-2 rounded-lg text-sm focus:ring-2 focus:ring-emerald-500 focus:outline-none"
            />
          </div>

          <Button variant="ghost" size="icon" className="relative">
            <Bell className="h-5 w-5" />
            <span className="absolute -top-1 -right-1 h-2 w-2 rounded-full bg-red-500"></span>
          </Button>

          <div className="flex items-center gap-2">
            <div className="h-8 w-8 rounded-full bg-gray-300 flex items-center justify-center">
              <User className="h-4 w-4 text-gray-600" />
            </div>
            <span className="hidden md:block text-sm font-medium text-gray-700">Admin User</span>
            <Button
              variant="ghost"
              size="icon"
              onClick={handleLogout}
              className="hidden md:block"
              aria-label="Logout"
            >
              <LogOut className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </div>
    </header>
  );
}