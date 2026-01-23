'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow
} from '@/components/ui/table';
import { getBookingsByStatus } from '@/lib/api';
import { Booking } from '@/types';
import { useParams } from 'next/navigation';

export default function BookingsByStatus() {
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const params = useParams();
  const status = params?.status as string;

  useEffect(() => {
    fetchBookings();
  }, [status]);

  const fetchBookings = async () => {
    try {
      setLoading(true);
      const response = await getBookingsByStatus(status.toUpperCase());
      setBookings(response.data);
    } catch (err) {
      setError(err instanceof Error ? err.message : `Failed to fetch ${status} bookings`);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="p-6">Loading {status} bookings...</div>;
  if (error) return <div className="p-6 text-red-500">Error: {error}</div>;

  const getTitle = () => {
    switch(status.toLowerCase()) {
      case 'pending': return 'Pending Bookings';
      case 'completed': return 'Completed Bookings';
      case 'cancelled': return 'Cancelled Bookings';
      case 'accepted': return 'Accepted Bookings';
      case 'in_progress': return 'In Progress Bookings';
      default: return `${status.charAt(0).toUpperCase() + status.slice(1)} Bookings`;
    }
  };

  const getStatusDisplay = (bookingStatus: string) => {
    switch(bookingStatus.toLowerCase()) {
      case 'pending': return { text: 'Pending', color: 'bg-yellow-100 text-yellow-800' };
      case 'accepted': return { text: 'Accepted', color: 'bg-blue-100 text-blue-800' };
      case 'in_progress': return { text: 'In Progress', color: 'bg-purple-100 text-purple-800' };
      case 'completed': return { text: 'Completed', color: 'bg-green-100 text-green-800' };
      case 'cancelled': return { text: 'Cancelled', color: 'bg-red-100 text-red-800' };
      default: return { text: bookingStatus, color: 'bg-gray-100 text-gray-800' };
    }
  };

  return (
    <div className="p-6 space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold">{getTitle()}</h1>
        <Button onClick={fetchBookings}>
          Refresh
        </Button>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>{getTitle()} List</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Booking ID</TableHead>
                <TableHead>Customer</TableHead>
                <TableHead>Service Type</TableHead>
                <TableHead>Vehicle Type</TableHead>
                <TableHead>Booking Date</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Total Amount</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {bookings.map((booking) => (
                <TableRow key={booking.id}>
                  <TableCell className="font-medium">#{booking.id}</TableCell>
                  <TableCell>{booking.customer_id}</TableCell>
                  <TableCell>{booking.service_type}</TableCell>
                  <TableCell>{booking.vehicle_type}</TableCell>
                  <TableCell>{new Date(booking.booking_date).toLocaleDateString()}</TableCell>
                  <TableCell>
                    <span className={`px-2 py-1 rounded-full text-xs ${getStatusDisplay(booking.status).color}`}>
                      {getStatusDisplay(booking.status).text}
                    </span>
                  </TableCell>
                  <TableCell>${booking.total_amount?.toFixed(2)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
}