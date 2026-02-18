'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Users, Calendar, DollarSign, Wrench } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line } from 'recharts';
import { useState, useEffect } from 'react';
import { getDashboardStats } from '@/lib/api';

export default function AdminDashboard() {
  const [dashboardData, setDashboardData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        setLoading(true);
        const response = await getDashboardStats();
        setDashboardData(response.data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'An error occurred');
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-lg">Loading dashboard...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-red-500">Error: {error}</div>
      </div>
    );
  }

  // Calculate growth percentages
  const bookingGrowth = dashboardData?.analytics_data?.length > 1
    ? Math.round(((dashboardData.analytics_data[dashboardData.analytics_data.length - 1]?.bookings || 0) - (dashboardData.analytics_data[0]?.bookings || 0)) / (dashboardData.analytics_data[0]?.bookings || 1) * 100)
    : 0;

  const revenueGrowth = dashboardData?.analytics_data?.length > 1
    ? Math.round(((dashboardData.analytics_data[dashboardData.analytics_data.length - 1]?.revenue || 0) - (dashboardData.analytics_data[0]?.revenue || 0)) / (dashboardData.analytics_data[0]?.revenue || 1) * 100)
    : 0;

  return (
    <div className="space-y-6 p-2 sm:p-4">
      {/* Analytics Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
        <Card className="bg-gradient-to-r from-emerald-500 to-emerald-600 text-white">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-xs sm:text-sm font-medium">Total Users</CardTitle>
            <Users className="h-4 w-4 opacity-80" />
          </CardHeader>
          <CardContent>
            <div className="text-xl sm:text-2xl font-bold">{dashboardData?.total_users || 0}</div>
            <p className="text-[0.6rem] sm:text-xs opacity-80">Active users in the system</p>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-r from-blue-500 to-blue-600 text-white">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-xs sm:text-sm font-medium">Total Bookings</CardTitle>
            <Calendar className="h-4 w-4 opacity-80" />
          </CardHeader>
          <CardContent>
            <div className="text-xl sm:text-2xl font-bold">{dashboardData?.total_bookings || 0}</div>
            <p className="text-[0.6rem] sm:text-xs opacity-80">{bookingGrowth >= 0 ? '+' : ''}{bookingGrowth}% from prev</p>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-r from-amber-500 to-amber-600 text-white">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-xs sm:text-sm font-medium">Total Revenue</CardTitle>
            <DollarSign className="h-4 w-4 opacity-80" />
          </CardHeader>
          <CardContent>
            <div className="text-xl sm:text-2xl font-bold">${dashboardData?.total_revenue?.toFixed(2) || '0.00'}</div>
            <p className="text-[0.6rem] sm:text-xs opacity-80">{revenueGrowth >= 0 ? '+' : ''}{revenueGrowth}% from prev</p>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-r from-purple-500 to-purple-600 text-white">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-xs sm:text-sm font-medium">Active Services</CardTitle>
            <Wrench className="h-4 w-4 opacity-80" />
          </CardHeader>
          <CardContent>
            <div className="text-xl sm:text-2xl font-bold">{dashboardData?.active_services || 0}</div>
            <p className="text-[0.6rem] sm:text-xs opacity-80">{dashboardData?.pending_services || 0} pending</p>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-r from-rose-500 to-rose-600 text-white col-span-full sm:col-auto">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-xs sm:text-sm font-medium">Completed Jobs</CardTitle>
            <Calendar className="h-4 w-4 opacity-80" />
          </CardHeader>
          <CardContent>
            <div className="text-xl sm:text-2xl font-bold">{dashboardData?.completed_jobs || 0}</div>
            <p className="text-[0.6rem] sm:text-xs opacity-80">Today's completed jobs</p>
          </CardContent>
        </Card>
      </div>

      {/* Charts Section - Stack on mobile */}
      <div className="space-y-4">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm sm:text-base">Bookings Trend</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="w-full overflow-x-auto">
              <ResponsiveContainer width="100%" height={200} minWidth={300} minHeight={150}>
                <LineChart data={dashboardData?.analytics_data || []}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" fontSize={10} />
                  <YAxis fontSize={10} />
                  <Tooltip />
                  <Line
                    type="monotone"
                    dataKey="bookings"
                    stroke="#10B981"
                    strokeWidth={2}
                    dot={{ fill: '#10B981', strokeWidth: 2, r: 4 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-sm sm:text-base">Revenue Analytics</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="w-full overflow-x-auto">
              <ResponsiveContainer width="100%" height={200} minWidth={300} minHeight={150}>
                <BarChart data={dashboardData?.analytics_data || []}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" fontSize={10} />
                  <YAxis fontSize={10} />
                  <Tooltip />
                  <Bar dataKey="revenue" fill="#3B82F6" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Recent Activity and Quick Actions - Stack on mobile */}
      <div className="space-y-4">
        {/* Recent Activity */}
        <Card>
          <CardHeader>
            <CardTitle className="text-sm sm:text-base">Recent Activity</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {dashboardData?.status_counts ? (
                (Object.entries(dashboardData.status_counts) as [string, number][]).map(([status, count], index) => (
                  <div key={index} className="flex items-center justify-between p-3 hover:bg-gray-50 rounded-lg">
                    <div className="flex items-center gap-3">
                      <div className="h-8 w-8 rounded-full bg-gray-100 flex items-center justify-center">
                        <div className={`h-3 w-3 rounded-full ${
                          status === 'PENDING' ? 'bg-blue-500' :
                          status === 'COMPLETED' ? 'bg-emerald-500' :
                          status === 'CANCELLED' ? 'bg-red-500' :
                          status === 'IN_PROGRESS' ? 'bg-amber-500' :
                          status === 'ACCEPTED' ? 'bg-indigo-500' :
                          status === 'ASSIGNED' ? 'bg-purple-500' : 'bg-gray-500'
                        }`}></div>
                      </div>
                      <span className="text-xs sm:text-sm">Booking {status.toLowerCase()}: {count} items</span>
                    </div>
                    <span className="text-xs text-gray-500">Just now</span>
                  </div>
                ))
              ) : (
                <div className="text-center py-4 text-gray-500">No recent activity</div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Quick Actions */}
        <Card>
          <CardHeader>
            <CardTitle className="text-sm sm:text-base">Quick Actions</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 sm:gap-3">
              <button className="text-left p-3 bg-emerald-50 hover:bg-emerald-100 rounded-lg transition-colors">
                <div className="font-medium text-emerald-800 text-sm">Add New Service</div>
                <div className="text-xs text-emerald-600">Quickly add a new service offering</div>
              </button>
              <button className="text-left p-3 bg-blue-50 hover:bg-blue-100 rounded-lg transition-colors">
                <div className="font-medium text-blue-800 text-sm">Manage Bookings</div>
                <div className="text-xs text-blue-600">View and update pending bookings</div>
              </button>
              <button className="text-left p-3 bg-purple-50 hover:bg-purple-100 rounded-lg transition-colors">
                <div className="font-medium text-purple-800 text-sm">Update Carousel</div>
                <div className="text-xs text-purple-600">Change homepage images</div>
              </button>
              <button className="text-left p-3 bg-amber-50 hover:bg-amber-100 rounded-lg transition-colors">
                <div className="font-medium text-amber-800 text-sm">Generate Report</div>
                <div className="text-xs text-amber-600">Export monthly analytics</div>
              </button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}