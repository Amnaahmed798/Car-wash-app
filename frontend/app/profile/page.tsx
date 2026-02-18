'use client';

import { useState, useEffect } from 'react';
import LayoutWrapper from '../components/layout/layout-wrapper';
import { FaUser, FaEdit, FaLock, FaTrash, FaStar, FaDownload, FaSignOutAlt, FaShieldAlt, FaHeadset, FaChevronRight, FaTimes } from 'react-icons/fa';

export default function ProfilePage() {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [cnic, setCnic] = useState('');
  const [serviceArea, setServiceArea] = useState('');
  const [vehicleDetails, setVehicleDetails] = useState<{make?: string; model?: string; license_plate?: string}>({});
  const [userRole, setUserRole] = useState('');
  const [isEditing, setIsEditing] = useState(false);
  const [showAccountDetails, setShowAccountDetails] = useState(false);
  const [showMembershipDetails, setShowMembershipDetails] = useState(false);
  const [showChangePassword, setShowChangePassword] = useState(false);
  const [showSupport, setShowSupport] = useState(false);
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [supportMessage, setSupportMessage] = useState('');
  const [membershipStatus, setMembershipStatus] = useState('');
  const [isPremium, setIsPremium] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  // Check authentication status and fetch user data
  useEffect(() => {
    const checkAuthAndFetchData = async () => {
      try {
        // In a real app, you would check for authentication token here
        const token = localStorage.getItem('access_token') || sessionStorage.getItem('access_token');

        if (token) {
          setIsAuthenticated(true);

          // Fetch user data from the backend
          const response = await fetch('http://localhost:8000/api/v1/profile', {
            headers: {
              'Authorization': `Bearer ${token}`,
              'Content-Type': 'application/json',
            },
          });

          if (response.ok) {
            const userData = await response.json();
            console.log('Profile API response:', userData); // DEBUG
            setName(userData.full_name || userData.name || '');
            setEmail(userData.email || '');
            setPhone(userData.phone_number || '');
            setCnic(userData.cnic_id || '');
            setServiceArea(userData.service_area || '');
            setVehicleDetails(
              typeof userData.vehicle_details === 'object' && userData.vehicle_details
                ? {
                    make: userData.vehicle_details.make || userData.vehicle_details.vehicle_type || '',
                    model: userData.vehicle_details.model || userData.vehicle_details.vehicle_model || '',
                    license_plate: userData.vehicle_details.license_plate || ''
                  }
                : { make: '', model: '', license_plate: '' }
            );
            setUserRole(userData.role || '');

            // Set membership status based on user data
            if (userData.membership_type) {
              setMembershipStatus(userData.membership_type);
              setIsPremium(true); // Any membership is considered premium
            } else if (userData.membership && userData.membership.type) {
              setMembershipStatus(userData.membership.type);
              setIsPremium(true); // Any membership is considered premium
            } else {
              setMembershipStatus('');
              setIsPremium(false);
            }
          } else {
            // Handle specific error cases
            if (response.status === 401) {
              // Token is invalid or expired, clear it
              localStorage.removeItem('access_token');
              sessionStorage.removeItem('access_token');
              setIsAuthenticated(false);
              setName('');
              setEmail('');
              setPhone('');
              setMembershipStatus('');
              setIsPremium(false);
            } else {
              // Other error occurred
              setName('');
              setEmail('');
              setPhone('');
              setMembershipStatus('');
              setIsPremium(false);
            }
          }
        } else {
          setIsAuthenticated(false);
        }
      } catch (error) {
        console.error('Error checking authentication or fetching user data:', error);
        setIsAuthenticated(false);
        setName('');
        setEmail('');
        setPhone('');
        setMembershipStatus('Basic Plan');
        setIsPremium(false);
      } finally {
        setIsLoading(false);
      }
    };

    checkAuthAndFetchData();
  }, []);

  const handleSave = async () => {
    try {
      // In a real app, you would save the changes to the backend
      const token = localStorage.getItem('access_token') || sessionStorage.getItem('access_token');

      if (!token) {
        alert('You must be logged in to save changes');
        return;
      }

      const response = await fetch('http://localhost:8000/api/v1/profile', {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          full_name: name,
          email: email,
          phone_number: phone,
        }),
      });

      if (response.ok) {
        setIsEditing(false);
        alert('Profile updated successfully!');
      } else {
        alert('Failed to update profile. Please try again.');
      }
    } catch (error) {
      console.error('Error saving profile:', error);
      alert('An error occurred while saving your profile. Please try again.');
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    // In a real app, you would send the password change request to the backend
    setShowChangePassword(false);
    setCurrentPassword('');
    setNewPassword('');
    setConfirmPassword('');
  };

  const handleSupportSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    // In a real app, you would send the support request to the backend
    setShowSupport(false);
    setSupportMessage('');
  };

  const handleSignOut = () => {
    // In a real app, you would handle the sign out process
    console.log('Signing out...');
  };

  const handleCancelMembership = async () => {
    if (window.confirm('Are you sure you want to cancel your membership?')) {
      try {
        const token = localStorage.getItem('access_token') || sessionStorage.getItem('access_token');
        if (!token) {
          throw new Error('User not authenticated');
        }

        // Update the user's profile to remove the membership
        const response = await fetch('http://localhost:8000/api/v1/profile', {
          method: 'PUT',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            membership_type: 'Basic Plan',
            membership_status: 'inactive'
          }),
        });

        if (!response.ok) {
          throw new Error('Failed to update profile');
        }

        setIsPremium(false);
        setMembershipStatus('Basic Plan');
        alert('Membership cancelled successfully');
      } catch (error) {
        console.error('Error cancelling membership:', error);
        alert('Failed to cancel membership. Please try again.');
      }
    }
  };

  const handlePlanChange = (newPlan: string) => {
    setMembershipStatus(newPlan);
    if (newPlan !== 'Basic Plan') {
      setIsPremium(true);
    } else {
      setIsPremium(false);
    }
  };

  // Function to update membership status in the backend
  const updateMembershipStatus = async (newStatus: string) => {
    try {
      const token = localStorage.getItem('access_token') || sessionStorage.getItem('access_token');
      if (!token) {
        throw new Error('User not authenticated');
      }

      const response = await fetch('http://localhost:8000/api/v1/profile', {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          membership_type: newStatus,
          membership_status: newStatus !== 'Basic Plan' ? 'active' : 'inactive'
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to update membership status');
      }

      const result = await response.json();
      console.log('Membership status updated successfully:', result);
    } catch (error) {
      console.error('Error updating membership status:', error);
      alert('Failed to update membership status. Please try again.');
    }
  };

  const handleDeleteAccount = () => {
    if (window.confirm('Are you sure you want to delete your account? This action cannot be undone.')) {
      // In a real app, you would send the delete account request to the backend
      console.log('Deleting account...');
    }
  };

  const handleClearData = () => {
    if (window.confirm('Are you sure you want to clear your saved data?')) {
      // In a real app, you would clear user preferences/data
      console.log('Clearing data...');
    }
  };

  return (
    <LayoutWrapper>
      <div className="min-h-screen bg-gradient-to-b from-blue-50 via-white to-gray-50 pt-4">
        <div className="container mx-auto px-4 max-w-md">
          {isLoading ? (
            <div className="flex justify-center items-center h-64">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
            </div>
          ) : isAuthenticated ? (
            <>
              {/* Profile Header */}
              <div className="bg-white rounded-2xl p-6 mb-4 shadow-sm border border-gray-100">
                <div className="flex items-center space-x-4">
                  <div className="relative">
                    <div className="w-16 h-16 rounded-full bg-gray-200 flex items-center justify-center">
                      <FaUser className="text-gray-500 text-2xl" />
                    </div>
                    <div className="absolute bottom-0 right-0 bg-primary rounded-full p-1">
                      <FaEdit className="text-white text-xs" />
                    </div>
                  </div>
                  <div className="flex-1">
                    <h2 className="text-lg font-bold text-gray-900">{name}</h2>
                    <p className="text-gray-600">{email}</p>
                  </div>
                  <button
                    onClick={() => setIsEditing(true)}
                    className="bg-primary/10 text-primary px-4 py-2 rounded-lg font-medium"
                  >
                    Edit
                  </button>
                </div>
              </div>

              {/* Account Card */}
              <div className="bg-white rounded-2xl p-6 mb-4 shadow-sm border border-gray-100">
                <h3 className="text-lg font-semibold mb-4 text-gray-900">Account</h3>

                {/* Account Details Section */}
                <div className="mb-4">
                  <button
                    onClick={() => setShowAccountDetails(!showAccountDetails)}
                    className="w-full text-left p-4 bg-gray-50 rounded-xl border border-gray-200 hover:bg-gray-100 transition-colors"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-medium text-gray-900">Account Details</span>
                      <FaChevronRight className={`text-gray-500 transition-transform ${showAccountDetails ? 'rotate-90' : ''}`} />
                    </div>
                  </button>

                  {/* Account Details Content - Collapsible */}
                  {showAccountDetails && (
                    <div className="mt-3 p-4 bg-white rounded-xl border border-gray-200">
                      <div className="space-y-3">
                        <div className="p-3 bg-gray-50 rounded-lg">
                          <label className="block text-xs font-medium text-gray-500 mb-1 uppercase tracking-wide">Name</label>
                          {isEditing ? (
                            <input
                              type="text"
                              value={name}
                              onChange={(e) => setName(e.target.value)}
                              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-primary bg-white"
                            />
                          ) : (
                            <p className="text-gray-900 font-medium">{name}</p>
                          )}
                        </div>

                        <div className="p-3 bg-gray-50 rounded-lg">
                          <label className="block text-xs font-medium text-gray-500 mb-1 uppercase tracking-wide">Email Address</label>
                          {isEditing ? (
                            <input
                              type="email"
                              value={email}
                              onChange={(e) => setEmail(e.target.value)}
                              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-primary bg-white"
                            />
                          ) : (
                            <p className="text-gray-900 font-medium">{email}</p>
                          )}
                        </div>

                        <div className="p-3 bg-gray-50 rounded-lg">
                          <label className="block text-xs font-medium text-gray-500 mb-1 uppercase tracking-wide">Phone Number</label>
                          {isEditing ? (
                            <input
                              type="tel"
                              value={phone}
                              onChange={(e) => setPhone(e.target.value)}
                              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-primary bg-white"
                            />
                          ) : (
                            <p className="text-gray-900 font-medium">{phone}</p>
                          )}
                        </div>

                        {isEditing ? (
                          <div className="flex space-x-3 pt-2">
                            <button
                              onClick={handleSave}
                              className="flex-1 bg-primary text-white py-2 px-4 rounded-lg font-medium hover:bg-secondary hover:text-primary"
                            >
                              Save Changes
                            </button>
                            <button
                              onClick={() => setIsEditing(false)}
                              className="flex-1 bg-gray-100 text-gray-700 py-2 px-4 rounded-lg font-medium hover:bg-gray-200"
                            >
                              Cancel
                            </button>
                          </div>
                        ) : (
                          <button
                            onClick={() => setIsEditing(true)}
                            className="w-full mt-3 bg-primary/10 text-primary py-2 px-4 rounded-lg font-medium hover:bg-secondary hover:text-secondary border border-primary/30"
                          >
                            Edit Details
                          </button>
                        )}
                      </div>

                      {/* Washer Information Section - Only show for washers */}
                      {userRole === 'WASHER' && (
                        <div className="mt-4 pt-4 border-t border-gray-200">
                          <h4 className="text-sm font-semibold text-gray-700 mb-3 uppercase tracking-wide">Washer Information</h4>
                          <div className="space-y-3">
                            <div className="p-3 bg-gray-50 rounded-lg">
                              <label className="block text-xs font-medium text-gray-500 mb-1 uppercase tracking-wide">Service Area</label>
                              <p className="text-gray-900 font-medium">{serviceArea || 'Not set'}</p>
                            </div>
                            <div className="p-3 bg-gray-50 rounded-lg">
                              <label className="block text-xs font-medium text-gray-500 mb-1 uppercase tracking-wide">CNIC</label>
                              <p className="text-gray-900 font-medium">{cnic || 'Not set'}</p>
                            </div>
                            <div className="p-3 bg-gray-50 rounded-lg">
                              <label className="block text-xs font-medium text-gray-500 mb-1 uppercase tracking-wide">Vehicle Type</label>
                              <p className="text-gray-900 font-medium">{vehicleDetails.make || 'Not set'}</p>
                            </div>
                            <div className="p-3 bg-gray-50 rounded-lg">
                              <label className="block text-xs font-medium text-gray-500 mb-1 uppercase tracking-wide">Vehicle Model</label>
                              <p className="text-gray-900 font-medium">{vehicleDetails.model || 'Not set'}</p>
                            </div>
                            <div className="p-3 bg-gray-50 rounded-lg">
                              <label className="block text-xs font-medium text-gray-500 mb-1 uppercase tracking-wide">License Plate</label>
                              <p className="text-gray-900 font-medium">{vehicleDetails.license_plate || 'Not set'}</p>
                            </div>
                          </div>
                        </div>
                      )}

                      {/* Change Password Section */}
                      <div className="mt-4 pt-4 border-t border-gray-200">
                        <button
                          onClick={() => setShowChangePassword(true)}
                          className="w-full flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
                        >
                          <span className="font-medium text-gray-900">Change Password</span>
                          <FaChevronRight className="text-gray-500" />
                        </button>
                      </div>

                      {/* Delete Account Button */}
                      <div className="mt-3 pt-3 border-t border-gray-200">
                        <button
                          onClick={handleDeleteAccount}
                          className="w-full bg-red-50 text-red-600 py-3 px-4 rounded-lg font-medium border border-red-200 hover:bg-red-100 flex items-center justify-center"
                        >
                          <FaTrash className="mr-2" />
                          Delete Account
                        </button>
                      </div>
                    </div>
                  )}
                </div>

                <div className="mb-3">
                  <button
                    onClick={() => setShowMembershipDetails(!showMembershipDetails)}
                    className="w-full text-left p-4 bg-gray-50 rounded-xl border border-gray-200 hover:bg-gray-100 transition-colors flex items-center justify-between"
                  >
                    <span className="font-medium text-gray-900">Membership</span>
                    <FaChevronRight className={`text-gray-500 transition-transform ${showMembershipDetails ? 'rotate-90' : ''}`} />
                  </button>

                  {/* Membership Details Content - Collapsible */}
                  {showMembershipDetails && (
                    <div className="mt-3 p-4 bg-gray-50 rounded-xl border border-gray-200">
                      <div className="space-y-4">
                        <div className="p-4 bg-white rounded-lg shadow-sm">
                          <label className="block text-xs font-medium text-gray-500 mb-1 uppercase tracking-wide">Current Plan</label>
                          <p className="text-lg font-semibold text-gray-900">{membershipStatus}</p>
                        </div>

                        <div className="p-4 bg-white rounded-lg shadow-sm">
                          <label className="block text-xs font-medium text-gray-500 mb-1 uppercase tracking-wide">Status</label>
                          <div className="flex items-center">
                            <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${
                              isPremium
                                ? 'bg-green-100 text-green-800'
                                : 'bg-gray-100 text-gray-600'
                            }`}>
                              {isPremium ? 'Active' : 'No Membership'}
                            </span>
                          </div>
                        </div>

                        {isPremium ? (
                          <>
                            <div className="p-4 bg-white rounded-lg shadow-sm">
                              <label className="block text-xs font-medium text-gray-500 mb-3 uppercase tracking-wide">Benefits</label>
                              <ul className="space-y-2">
                                {membershipStatus.toLowerCase() === 'silver' && (
                                  <>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">10% discount on all services</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Standard priority booking</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Free cancellation up to 4 hours</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Basic service access</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Loyalty points multiplier (1.2x)</span>
                                    </li>
                                  </>
                                )}
                                {membershipStatus.toLowerCase() === 'gold' && (
                                  <>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">20% discount on all services</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">High priority booking</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Free cancellation up to 2 hours</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Extended service access</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Loyalty points multiplier (1.5x)</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Complimentary basic add-ons</span>
                                    </li>
                                  </>
                                )}
                                {(membershipStatus.toLowerCase() === 'platinum' || membershipStatus.toLowerCase() === 'premium' || membershipStatus.toLowerCase() === 'vip') && (
                                  <>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">30% discount on all services</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Highest priority booking</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Free cancellation anytime</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Premium service access</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Loyalty points multiplier (2x)</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Complimentary premium add-ons</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Quarterly service assessments</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Early access to new services</span>
                                    </li>
                                    <li className="flex items-start">
                                      <span className="text-primary mr-2 mt-1">✓</span>
                                      <span className="text-gray-700">Personal service advisor</span>
                                    </li>
                                  </>
                                )}
                              </ul>
                            </div>

                            <button
                              onClick={handleCancelMembership}
                              className="w-full bg-white text-red-600 py-3 px-4 rounded-lg font-medium border border-red-200 hover:bg-red-50 flex items-center justify-center transition-colors"
                            >
                              <FaTrash className="mr-2" />
                              Cancel Membership
                            </button>
                          </>
                        ) : (
                          // No membership - show option to get membership
                          <div className="p-4 bg-white rounded-lg shadow-sm">
                            <label className="block text-xs font-medium text-gray-500 mb-3 uppercase tracking-wide">Membership Benefits</label>
                            <p className="text-gray-600 text-sm mb-4">Join our membership program to enjoy exclusive benefits and discounts.</p>

                            <select
                              value={membershipStatus}
                              onChange={(e) => handlePlanChange(e.target.value)}
                              className="w-full p-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-primary bg-white mb-3"
                            >
                              <option value="">Select a membership plan</option>
                              <option value="Silver">Silver Plan - SAR 89/month</option>
                              <option value="Gold">Gold Plan - SAR 149/month</option>
                              <option value="Platinum">Platinum Plan - SAR 199/month</option>
                            </select>

                            <button
                              onClick={async () => {
                                if (!membershipStatus) {
                                  alert('Please select a membership plan first');
                                  return;
                                }
                                // In a real app, this would handle the payment and plan upgrade
                                try {
                                  await updateMembershipStatus(membershipStatus);
                                  alert(`Plan changed to ${membershipStatus}. In a real app, payment would be processed.`);
                                  // Update the UI to reflect premium status
                                  setIsPremium(true);
                                } catch (error) {
                                  console.error('Error updating membership:', error);
                                }
                              }}
                              className="w-full bg-primary text-white py-2 px-4 rounded-lg font-medium hover:bg-secondary hover:text-primary"
                            >
                              Get Membership
                            </button>
                          </div>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              </div>

              {/* Data Card */}
              <div className="bg-white rounded-2xl p-6 mb-4 shadow-sm border border-gray-100">
                <h3 className="text-lg font-semibold mb-4 text-gray-900">Data</h3>

                <div className="mb-3">
                  <a href="/privacy" className="block">
                    <button className="w-full text-left p-4 bg-gray-50 rounded-xl border border-gray-200 hover:bg-gray-100 transition-colors flex items-center justify-between">
                      <span className="font-medium text-gray-900">Privacy Policy</span>
                      <FaChevronRight className="text-gray-500" />
                    </button>
                  </a>
                </div>

                <button
                  onClick={() => setShowSupport(true)}
                  className="w-full text-left p-4 bg-gray-50 rounded-xl border border-gray-200 hover:bg-gray-100 transition-colors flex items-center justify-between"
                >
                  <span className="font-medium text-gray-900">Support</span>
                  <FaChevronRight className="text-gray-500" />
                </button>
              </div>

              {/* Sign Out Section */}
              <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
                <button
                  onClick={handleSignOut}
                  className="w-full bg-red-600 text-white py-4 px-6 rounded-xl font-bold text-lg hover:bg-red-700 transition-colors"
                >
                  <div className="flex items-center justify-center">
                    <FaSignOutAlt className="mr-2" />
                    Sign Out
                  </div>
                </button>
              </div>
            </>
          ) : (
            // Not authenticated - show sign in/up prompt
            <div className="bg-white rounded-2xl p-8 shadow-sm border border-gray-100 text-center">
              <div className="w-16 h-16 rounded-full bg-gray-100 flex items-center justify-center mx-auto mb-4">
                <FaUser className="text-gray-400 text-2xl" />
              </div>
              <h2 className="text-xl font-bold text-gray-900 mb-2">Welcome to Sandpiper!</h2>
              <p className="text-gray-600 mb-6">
                Sign in to access your profile, bookings, and personalized services.
              </p>
              <div className="space-y-3">
                <a href="/login" className="block">
                  <button className="w-full bg-primary text-white py-3 px-4 rounded-xl font-medium hover:bg-[#FCD34D] hover:text-[#3B7C87] transition-colors">
                    Sign In to Your Account
                  </button>
                </a>
                <a href="/register" className="block">
                  <button className="w-full bg-white text-gray-700 py-3 px-4 rounded-xl font-medium border border-gray-300 hover:bg-gray-50 transition-colors">
                    Create New Account
                  </button>
                </a>
              </div>
              <p className="text-xs text-gray-500 mt-6">
                By signing in, you agree to our <a href="/privacy" className="text-primary hover:underline">Privacy Policy</a>
              </p>
            </div>
          )}
        </div>

        {/* Change Password Modal */}
        {showChangePassword && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
            <div className="bg-white rounded-2xl p-6 w-full max-w-sm">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-xl font-bold text-gray-900">Change Password</h2>
                <button
                  onClick={() => setShowChangePassword(false)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <FaTimes />
                </button>
              </div>

              <form onSubmit={handleChangePassword} className="space-y-4 mb-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Current Password</label>
                  <input
                    type="password"
                    value={currentPassword}
                    onChange={(e) => setCurrentPassword(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-primary"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">New Password</label>
                  <input
                    type="password"
                    value={newPassword}
                    onChange={(e) => setNewPassword(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-primary"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Confirm New Password</label>
                  <input
                    type="password"
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-primary"
                    required
                  />
                </div>

                <button
                  type="submit"
                  className="w-full bg-primary text-white py-3 px-4 rounded-xl font-medium hover:bg-secondary hover:text-primary"
                >
                  Confirm
                </button>
              </form>
            </div>
          </div>
        )}

        {/* Support Modal */}
        {showSupport && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
            <div className="bg-white rounded-2xl p-6 w-full max-w-sm">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-xl font-bold text-gray-900">Support</h2>
                <button
                  onClick={() => setShowSupport(false)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <FaTimes />
                </button>
              </div>

              <form onSubmit={handleSupportSubmit} className="space-y-4 mb-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Your Message</label>
                  <textarea
                    rows={4}
                    value={supportMessage}
                    onChange={(e) => setSupportMessage(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-primary resize-none"
                    placeholder="Describe your issue or question..."
                    required
                  ></textarea>
                </div>

                <button
                  type="submit"
                  className="w-full bg-primary text-white py-3 px-4 rounded-xl font-medium hover:bg-secondary hover:text-primary"
                >
                  Send Message
                </button>
              </form>
            </div>
          </div>
        )}
      </div>
    </LayoutWrapper>
  );
}

