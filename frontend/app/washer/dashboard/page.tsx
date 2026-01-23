'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { FaCalendar, FaClock, FaMapMarkerAlt, FaUser, FaPhone, FaCar, FaCheck, FaTimes, FaExclamationTriangle, FaInfoCircle, FaUserFriends } from 'react-icons/fa';

// Import the API functions
import { getWasherBookings, joinBooking, leaveBooking, updateBookingStatus } from '@/lib/api';

const WasherDashboard = () => {
  const [availableBookings, setAvailableBookings] = useState<any[]>([]);
  const [joinedBookings, setJoinedBookings] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'available' | 'joined'>('available');
  const [notifications, setNotifications] = useState<any[]>([]);
  const [teamDetails, setTeamDetails] = useState<{[key: string]: any}>({});
  const router = useRouter();

  useEffect(() => {
    // Check if user is washer
    const userStr = localStorage.getItem('user');
    if (!userStr) {
      router.push('/login');
      return;
    }

    const user = JSON.parse(userStr);
    if (user.role !== 'WASHER') {
      router.push('/'); // Redirect non-washers
      return;
    }

    // Fetch bookings from the API
    fetchBookings();
  }, []);

  const fetchBookings = async () => {
    try {
      setLoading(true);

      // Get available bookings for this washer
      const response = await getWasherBookings();
      const allBookings = response.data || [];

      // Get current user ID
      const currentUserId = getCurrentUserId();

      // Separate available and joined bookings
      const available = allBookings.filter((booking: any) =>
        booking.status === 'PENDING' &&
        !booking.assigned_washers?.includes(currentUserId) // Using helper function
      );

      const joined = allBookings.filter((booking: any) =>
        booking.assigned_washers?.includes(currentUserId) ||
        booking.status === 'TEAM_FORMED' ||
        booking.status === 'ON_THE_WAY' ||
        booking.status === 'IN_PROGRESS' ||
        booking.status === 'COMPLETED'
      );

      setAvailableBookings(available);
      setJoinedBookings(joined);
    } catch (error) {
      console.error('Error fetching bookings:', error);
      alert('Failed to fetch bookings. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleJoinBooking = async (bookingId: string) => {
    try {
      await joinBooking(bookingId);
      alert('Successfully joined the booking!');
      fetchBookings(); // Refresh the booking lists
    } catch (error) {
      console.error('Error joining booking:', error);
      alert('Failed to join booking. Please try again.');
    }
  };

  const handleLeaveBooking = async (bookingId: string) => {
    try {
      await leaveBooking(bookingId);
      alert('Successfully left the booking.');
      fetchBookings(); // Refresh the booking lists
    } catch (error) {
      console.error('Error leaving booking:', error);
      alert('Failed to leave booking. Please try again.');
    }
  };

  const handleUpdateStatus = async (bookingId: string, newStatus: string) => {
    try {
      await updateBookingStatus(bookingId, newStatus);
      alert(`Booking status updated to ${newStatus}`);
      fetchBookings(); // Refresh the booking lists
    } catch (error) {
      console.error('Error updating booking status:', error);
      alert('Failed to update booking status. Please try again.');
    }
  };

  // Helper function to get user from localStorage
  const getCurrentUser = () => {
    const userStr = localStorage.getItem('user');
    return userStr ? JSON.parse(userStr) : null;
  };

  // Helper function to get user ID
  const getCurrentUserId = () => {
    const user = getCurrentUser();
    return user ? user.id : null;
  };

  // Simulate fetching team details for bookings
  useEffect(() => {
    if (joinedBookings.length > 0) {
      const fetchTeamDetails = async () => {
        const details: {[key: string]: any} = {};

        for (const booking of joinedBookings) {
          // In a real app, fetch team members from API
          // For now, we'll simulate the team details
          details[booking.id] = {
            id: booking.id,
            team_size: booking.required_washers,
            current_count: booking.assigned_washers?.length || 0,
            team_members: booking.assigned_washers || [],
            status: booking.status
          };
        }

        setTeamDetails(details);
      };

      fetchTeamDetails();
    }
  }, [joinedBookings]);

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-secondary mx-auto"></div>
          <p className="mt-4 text-primary">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex">
              <div className="flex-shrink-0 flex items-center">
                <h1 className="text-xl font-bold text-primary">Washer Dashboard</h1>
              </div>
              <div className="flex-1 flex justify-center">
                <nav className="flex space-x-1 sm:space-x-8">
                  <Link href="/washer/dashboard" className="border-b-2 border-secondary text-primary inline-flex items-center px-1 pt-1 text-xs sm:text-sm font-medium min-w-[60px]">
                    Bookings
                  </Link>
                  <Link href="/washer/profile" className="text-primary hover:text-secondary inline-flex items-center px-1 pt-1 text-xs sm:text-sm font-medium min-w-[60px]">
                    Profile
                  </Link>
                  <Link href="/washer/earnings" className="text-primary hover:text-secondary inline-flex items-center px-1 pt-1 text-xs sm:text-sm font-medium min-w-[60px]">
                    Earnings
                  </Link>
                </nav>
              </div>
            </div>
            <div className="flex items-center space-x-2">
              <button
                onClick={() => {
                  localStorage.removeItem('access_token');
                  localStorage.removeItem('refresh_token');
                  localStorage.removeItem('user');
                  router.push('/login');
                }}
                className="px-2 sm:px-4 py-1 sm:py-2 text-xs sm:text-sm font-medium text-white bg-primary rounded-md hover:bg-secondary min-w-[60px]"
              >
                Logout
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="py-6">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between space-y-2 lg:space-y-0">
            <div className="flex-1 min-w-0">
              <h2 className="text-xl font-bold leading-6 text-primary sm:text-2xl">
                Your Bookings
              </h2>
              <p className="mt-1 text-xs sm:text-sm text-primary">
                Manage your available bookings and team assignments
              </p>
            </div>
          </div>

          {/* Tab Navigation */}
          <div className="mt-4 border-b border-gray-200">
            <nav className="-mb-px flex space-x-8">
              <button
                onClick={() => setActiveTab('available')}
                className={`whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm ${
                  activeTab === 'available'
                    ? 'border-secondary text-secondary'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                Available Bookings
                <span className="ml-2 bg-gray-100 text-gray-800 text-xs font-medium px-2 py-0.5 rounded-full">
                  {availableBookings.length}
                </span>
              </button>
              <button
                onClick={() => setActiveTab('joined')}
                className={`whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm ${
                  activeTab === 'joined'
                    ? 'border-secondary text-secondary'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                My Bookings
                <span className="ml-2 bg-gray-100 text-gray-800 text-xs font-medium px-2 py-0.5 rounded-full">
                  {joinedBookings.length}
                </span>
              </button>
            </nav>
          </div>

          {/* Content based on active tab */}
          {activeTab === 'available' && (
            <div className="mt-6">
              <h3 className="text-lg font-medium text-primary mb-4">Available Bookings</h3>

              {availableBookings.length === 0 ? (
                <div className="text-center py-12">
                  <FaInfoCircle className="mx-auto h-12 w-12 text-gray-400" />
                  <h3 className="mt-2 text-sm font-medium text-gray-900">No available bookings</h3>
                  <p className="mt-1 text-sm text-gray-500">There are currently no bookings available for you.</p>
                </div>
              ) : (
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {availableBookings.map((booking) => (
                    <div key={booking.id} className="bg-white overflow-hidden shadow rounded-lg">
                      <div className="px-4 py-5 sm:p-6">
                        <div className="flex justify-between items-start">
                          <div>
                            <h4 className="text-lg font-semibold text-primary">{booking.service_type}</h4>
                            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                              {booking.status}
                            </span>
                          </div>
                          <div className="flex items-center">
                            <FaUserFriends className="mr-1 text-gray-500" />
                            <span className="text-sm text-gray-600">{booking.required_washers} member{booking.required_washers > 1 ? 's' : ''}</span>
                          </div>
                        </div>

                        <div className="mt-4 space-y-2">
                          <div className="flex items-center text-sm text-gray-600">
                            <FaUser className="mr-2 flex-shrink-0 text-gray-400" />
                            <span>{booking.customer_name}</span>
                          </div>

                          <div className="flex items-center text-sm text-gray-600">
                            <FaPhone className="mr-2 flex-shrink-0 text-gray-400" />
                            <span>{booking.customer_phone}</span>
                          </div>

                          <div className="flex items-center text-sm text-gray-600">
                            <FaCar className="mr-2 flex-shrink-0 text-gray-400" />
                            <span>{booking.vehicle_type}</span>
                          </div>

                          <div className="flex items-center text-sm text-gray-600">
                            <FaCalendar className="mr-2 flex-shrink-0 text-gray-400" />
                            <span>{new Date(booking.booking_date).toLocaleDateString()}</span>
                          </div>

                          <div className="flex items-center text-sm text-gray-600">
                            <FaClock className="mr-2 flex-shrink-0 text-gray-400" />
                            <span>{booking.booking_time}</span>
                          </div>

                          <div className="flex items-center text-sm text-gray-600">
                            <FaMapMarkerAlt className="mr-2 flex-shrink-0 text-gray-400" />
                            <span>{booking.location}</span>
                          </div>

                          <div className="mt-3 pt-3 border-t border-gray-200">
                            <div className="flex justify-between items-center">
                              <span className="text-lg font-bold text-primary">PKR {booking.total_amount}</span>
                              <button
                                onClick={() => handleJoinBooking(booking.id)}
                                className="inline-flex items-center px-3 py-1 border border-transparent text-sm font-medium rounded-md text-white bg-primary hover:bg-secondary focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary"
                              >
                                Join Team
                              </button>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {activeTab === 'joined' && (
            <div className="mt-6">
              <h3 className="text-lg font-medium text-primary mb-4">My Bookings</h3>

              {joinedBookings.length === 0 ? (
                <div className="text-center py-12">
                  <FaExclamationTriangle className="mx-auto h-12 w-12 text-gray-400" />
                  <h3 className="mt-2 text-sm font-medium text-gray-900">No bookings assigned</h3>
                  <p className="mt-1 text-sm text-gray-500">You haven't joined any bookings yet. Browse available bookings to get started.</p>
                </div>
              ) : (
                <div className="space-y-4">
                  {joinedBookings.map((booking) => {
                    const teamInfo = teamDetails[booking.id] || {
                      team_size: booking.required_washers,
                      current_count: booking.assigned_washers?.length || 0,
                      team_members: booking.assigned_washers || [],
                      status: booking.status
                    };

                    return (
                      <div key={booking.id} className="bg-white overflow-hidden shadow rounded-lg">
                        <div className="px-4 py-5 sm:p-6">
                          <div className="flex justify-between items-start">
                            <div>
                              <h4 className="text-lg font-semibold text-primary">{booking.service_type}</h4>
                              <div className="flex items-center mt-1">
                                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                                  booking.status === 'PENDING' ? 'bg-gray-100 text-gray-800' :
                                  booking.status === 'TEAM_FORMED' ? 'bg-green-100 text-green-800' :
                                  booking.status === 'ON_THE_WAY' ? 'bg-blue-100 text-blue-800' :
                                  booking.status === 'IN_PROGRESS' ? 'bg-yellow-100 text-yellow-800' :
                                  booking.status === 'COMPLETED' ? 'bg-purple-100 text-purple-800' :
                                  'bg-red-100 text-red-800'
                                }`}>
                                  {booking.status.replace('_', ' ')}
                                </span>
                                <span className="ml-2 inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-primary/20 text-primary">
                                  <FaUserFriends className="mr-1" />
                                  {teamInfo.current_count}/{teamInfo.team_size} members
                                </span>
                              </div>
                            </div>
                            <div className="flex space-x-2">
                              {(booking.status === 'PENDING' || booking.status === 'JOINING') && (
                                <button
                                  onClick={() => handleLeaveBooking(booking.id)}
                                  className="inline-flex items-center px-3 py-1 border border-gray-300 text-sm font-medium rounded-md text-red-700 bg-white hover:bg-red-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500"
                                >
                                  Leave
                                </button>
                              )}
                            </div>
                          </div>

                          <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
                            <div className="space-y-3">
                              <div className="flex items-center text-sm text-gray-600">
                                <FaUser className="mr-2 flex-shrink-0 text-gray-400" />
                                <span>{booking.customer_name}</span>
                              </div>

                              <div className="flex items-center text-sm text-gray-600">
                                <FaPhone className="mr-2 flex-shrink-0 text-gray-400" />
                                <span>{booking.customer_phone}</span>
                              </div>

                              <div className="flex items-center text-sm text-gray-600">
                                <FaCar className="mr-2 flex-shrink-0 text-gray-400" />
                                <span>{booking.vehicle_type}</span>
                              </div>

                              <div className="flex items-center text-sm text-gray-600">
                                <FaCalendar className="mr-2 flex-shrink-0 text-gray-400" />
                                <span>{new Date(booking.booking_date).toLocaleDateString()}</span>
                              </div>

                              <div className="flex items-center text-sm text-gray-600">
                                <FaClock className="mr-2 flex-shrink-0 text-gray-400" />
                                <span>{booking.booking_time}</span>
                              </div>
                            </div>

                            <div className="space-y-3">
                              <div className="flex items-center text-sm text-gray-600">
                                <FaMapMarkerAlt className="mr-2 flex-shrink-0 text-gray-400" />
                                <span>{booking.location}</span>
                              </div>

                              <div className="text-lg font-bold text-primary">PKR {booking.total_amount}</div>

                              <div className="mt-3">
                                {booking.status === 'TEAM_FORMED' && (
                                  <button
                                    onClick={() => handleUpdateStatus(booking.id, 'ON_THE_WAY')}
                                    className="w-full inline-flex justify-center items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                                  >
                                    On the Way
                                  </button>
                                )}

                                {booking.status === 'ON_THE_WAY' && (
                                  <button
                                    onClick={() => handleUpdateStatus(booking.id, 'IN_PROGRESS')}
                                    className="w-full inline-flex justify-center items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-yellow-600 hover:bg-yellow-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-yellow-500"
                                  >
                                    Start Service
                                  </button>
                                )}

                                {booking.status === 'IN_PROGRESS' && (
                                  <button
                                    onClick={() => handleUpdateStatus(booking.id, 'COMPLETED')}
                                    className="w-full inline-flex justify-center items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500"
                                  >
                                    Complete Service
                                  </button>
                                )}
                              </div>
                            </div>
                          </div>

                          {/* Team Members Section */}
                          {teamInfo.team_members && teamInfo.team_members.length > 0 && (
                            <div className="mt-4 pt-4 border-t border-gray-200">
                              <h5 className="text-sm font-medium text-gray-900 mb-2">Team Members</h5>
                              <div className="flex flex-wrap gap-2">
                                {teamInfo.team_members.map((memberId: string, index: number) => {
                                  // In a real app, we'd fetch washer details from the API
                                  // For now, we'll just display generic names
                                  const isCurrentUser = memberId === getCurrentUserId();
                                  return (
                                    <span
                                      key={memberId}
                                      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                                        isCurrentUser
                                          ? 'bg-blue-100 text-blue-800'
                                          : 'bg-gray-100 text-gray-800'
                                      }`}
                                    >
                                      Washer {index + 1}
                                      {isCurrentUser && " (You)"}
                                    </span>
                                  );
                                })}
                              </div>
                            </div>
                          )}
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          )}
        </div>
      </main>
    </div>
  );
};

export default WasherDashboard;