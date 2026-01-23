'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { registerUser } from '@/lib/auth-service';

const RegisterPage = () => {
  const [formData, setFormData] = useState({
    full_name: '',
    email: '',
    phone_number: '',
    role: 'CUSTOMER', // Default to customer
    password: '',
    confirm_password: '',
    accept_terms: false,
    cnic_id: '',
    service_area: '',
    vehicle_details: {
      make: '',
      model: '',
      license_plate: ''
    }
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value, type } = e.target;
    const checked = type === 'checkbox' ? (e.target as HTMLInputElement).checked : undefined;

    setFormData({
      ...formData,
      [name]: type === 'checkbox' ? checked : value
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    // Validate passwords match
    if (formData.password !== formData.confirm_password) {
      setError('Passwords do not match');
      return;
    }

    // Validate terms acceptance
    if (!formData.accept_terms) {
      setError('You must accept the terms and conditions');
      return;
    }

    setLoading(true);

    try {
      // Prepare user data based on role
      const userData: any = {
        email: formData.email,
        full_name: formData.full_name,
        password: formData.password,
        role: formData.role as 'CUSTOMER' | 'WASHER',
        phone_number: formData.phone_number || undefined
      };

      // Add washer-specific fields if role is WASHER
      if (formData.role === 'WASHER') {
        // For washers, add the washer-specific fields that should be in the UserCreate model
        if (formData.cnic_id) userData.cnic_id = formData.cnic_id;
        if (formData.service_area) userData.service_area = formData.service_area;

        // Only send vehicle_details if ALL required fields are filled (to ensure proper schema)
        const { make, model, license_plate } = formData.vehicle_details;
        if (make && model && license_plate) {
          // Send complete vehicle details
          userData.vehicle_details = {
            make,
            model,
            license_plate
          };
        }
      }

      // Use the auth service function which handles the correct endpoint based on role
      const result = await registerUser(userData);

      // Show success message and redirect to email verification
      alert('Registration successful! Please check your email for verification instructions.');
      // Redirect to email verification page with user ID and email
      router.push(`/verify-email?email=${encodeURIComponent(formData.email)}&userId=${encodeURIComponent(result.user_id)}`);
    } catch (err: any) {
      let errorMessage = 'Registration failed. Please try again.';
      if (err && typeof err === 'object') {
        if (err.message) {
          errorMessage = err.message;
        } else if (err.detail) {
          errorMessage = err.detail;
        } else {
          errorMessage = JSON.stringify(err);
        }
      } else if (typeof err === 'string') {
        errorMessage = err;
      }
      setError(errorMessage);
      console.error('Registration error details:', err);
      console.error('Registration error message:', errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-background flex flex-col justify-center py-12 sm:px-6 lg:px-8">
      <div className="sm:mx-auto sm:w-full sm:max-w-md">
        <h2 className="mt-6 text-center text-3xl font-extrabold text-primary">
          Create a new account
        </h2>
        <p className="mt-2 text-center text-sm text-gray-600">
          Or{' '}
          <Link href="/login" className="font-medium text-secondary hover:text-yellow-500">
            sign in to your existing account
          </Link>
        </p>
      </div>

      <div className="mt-8 sm:mx-auto sm:w-full sm:max-w-md">
        <div className="bg-white py-8 px-4 shadow sm:rounded-lg sm:px-10">
          {error && (
            <div className="mb-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
              {error}
            </div>
          )}

          <form className="space-y-6" onSubmit={handleSubmit}>
            <div>
              <label htmlFor="full_name" className="block text-sm font-medium text-primary">
                Full Name
              </label>
              <div className="mt-1">
                <input
                  id="full_name"
                  name="full_name"
                  type="text"
                  required
                  value={formData.full_name}
                  onChange={handleChange}
                  className="appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-secondary focus:border-secondary sm:text-sm"
                />
              </div>
            </div>

            <div>
              <label htmlFor="email" className="block text-sm font-medium text-primary">
                Email address
              </label>
              <div className="mt-1">
                <input
                  id="email"
                  name="email"
                  type="email"
                  autoComplete="email"
                  required
                  value={formData.email}
                  onChange={handleChange}
                  className="appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-secondary focus:border-secondary sm:text-sm"
                />
              </div>
            </div>

            <div>
              <label htmlFor="phone_number" className="block text-sm font-medium text-primary">
                Phone Number (Optional)
              </label>
              <div className="mt-1">
                <input
                  id="phone_number"
                  name="phone_number"
                  type="tel"
                  value={formData.phone_number}
                  onChange={handleChange}
                  className="appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-secondary focus:border-secondary sm:text-sm"
                  placeholder="+1 (555) 123-4567"
                />
              </div>
            </div>

            <div>
              <label htmlFor="role" className="block text-sm font-medium text-primary">
                Account Type
              </label>
              <div className="mt-1">
                <select
                  id="role"
                  name="role"
                  value={formData.role}
                  onChange={handleChange}
                  className="appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-secondary focus:border-secondary sm:text-sm"
                >
                  <option value="CUSTOMER">Customer</option>
                  <option value="WASHER">Washer</option>
                </select>
              </div>
              {formData.role === 'WASHER' && (
                <>
                  <p className="mt-2 text-sm text-primary">
                    Note: Washer accounts require admin approval before activation.
                  </p>
                  <div className="mt-4">
                    <label htmlFor="cnic_id" className="block text-sm font-medium text-primary">
                      CNIC ID (for verification)
                    </label>
                    <div className="mt-1">
                      <input
                        id="cnic_id"
                        name="cnic_id"
                        type="text"
                        value={formData.cnic_id}
                        onChange={handleChange}
                        className="appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-secondary focus:border-secondary sm:text-sm"
                        placeholder="e.g., 12345-6789012-3"
                      />
                    </div>
                  </div>
                  <div className="mt-4">
                    <label htmlFor="service_area" className="block text-sm font-medium text-primary">
                      Service Area
                    </label>
                    <div className="mt-1">
                      <input
                        id="service_area"
                        name="service_area"
                        type="text"
                        value={formData.service_area}
                        onChange={handleChange}
                        className="appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-secondary focus:border-secondary sm:text-sm"
                        placeholder="e.g., Downtown, Karachi"
                      />
                    </div>
                  </div>
                  <div className="mt-4">
                    <label htmlFor="vehicle_make" className="block text-sm font-medium text-primary">
                      Vehicle Make
                    </label>
                    <div className="mt-1">
                      <input
                        id="vehicle_make"
                        name="vehicle_make"
                        type="text"
                        value={formData.vehicle_details?.make || ''}
                        onChange={(e) => {
                          setFormData({
                            ...formData,
                            vehicle_details: {
                              ...formData.vehicle_details,
                              make: e.target.value
                            }
                          });
                        }}
                        className="appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-secondary focus:border-secondary sm:text-sm"
                        placeholder="e.g., Toyota"
                      />
                    </div>
                  </div>
                  <div className="mt-4">
                    <label htmlFor="vehicle_model" className="block text-sm font-medium text-primary">
                      Vehicle Model
                    </label>
                    <div className="mt-1">
                      <input
                        id="vehicle_model"
                        name="vehicle_model"
                        type="text"
                        value={formData.vehicle_details?.model || ''}
                        onChange={(e) => {
                          setFormData({
                            ...formData,
                            vehicle_details: {
                              ...formData.vehicle_details,
                              model: e.target.value
                            }
                          });
                        }}
                        className="appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-secondary focus:border-secondary sm:text-sm"
                        placeholder="e.g., Hiace"
                      />
                    </div>
                  </div>
                  <div className="mt-4">
                    <label htmlFor="license_plate" className="block text-sm font-medium text-primary">
                      License Plate
                    </label>
                    <div className="mt-1">
                      <input
                        id="license_plate"
                        name="license_plate"
                        type="text"
                        value={formData.vehicle_details?.license_plate || ''}
                        onChange={(e) => {
                          setFormData({
                            ...formData,
                            vehicle_details: {
                              ...formData.vehicle_details,
                              license_plate: e.target.value
                            }
                          });
                        }}
                        className="appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-secondary focus:border-secondary sm:text-sm"
                        placeholder="e.g., ABC-123"
                      />
                    </div>
                  </div>
                </>
              )}
            </div>

            <div>
              <label htmlFor="password" className="block text-sm font-medium text-primary">
                Password
              </label>
              <div className="mt-1">
                <input
                  id="password"
                  name="password"
                  type="password"
                  autoComplete="new-password"
                  required
                  value={formData.password}
                  onChange={handleChange}
                  className="appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-secondary focus:border-secondary sm:text-sm"
                />
              </div>
            </div>

            <div>
              <label htmlFor="confirm_password" className="block text-sm font-medium text-primary">
                Confirm Password
              </label>
              <div className="mt-1">
                <input
                  id="confirm_password"
                  name="confirm_password"
                  type="password"
                  autoComplete="new-password"
                  required
                  value={formData.confirm_password}
                  onChange={handleChange}
                  className="appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-secondary focus:border-secondary sm:text-sm"
                />
              </div>
            </div>

            <div className="flex items-start">
              <div className="flex items-center h-5">
                <input
                  id="accept_terms"
                  name="accept_terms"
                  type="checkbox"
                  checked={formData.accept_terms}
                  onChange={handleChange}
                  required
                  className="focus:ring-secondary h-4 w-4 text-secondary border-gray-300 rounded"
                />
              </div>
              <div className="ml-3 text-sm">
                <label htmlFor="accept_terms" className="font-medium text-primary">
                  I agree to the{' '}
                  <a href="#" className="text-secondary hover:text-yellow-500">
                    Terms and Conditions
                  </a>{' '}
                  and{' '}
                  <a href="#" className="text-secondary hover:text-yellow-500">
                    Privacy Policy
                  </a>
                </label>
              </div>
            </div>

            <div>
              <button
                type="submit"
                disabled={loading}
                className="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-secondary hover:bg-yellow-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-secondary disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? 'Creating account...' : 'Create account'}
              </button>
            </div>
          </form>

          <div className="mt-6">
            <div className="relative">
              <div className="absolute inset-0 flex items-center">
                <div className="w-full border-t border-gray-300" />
              </div>
              <div className="relative flex justify-center text-sm">
                <span className="px-2 bg-white text-primary">Or sign up with</span>
              </div>
            </div>

            <div className="mt-6 grid grid-cols-2 gap-3">
              <button
                type="button"
                className="w-full inline-flex justify-center py-2 px-4 border border-gray-300 rounded-md shadow-sm bg-white text-sm font-medium text-primary hover:bg-gray-50"
              >
                <span className="sr-only">Sign up with Google</span>
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M12.48 10.92v3.28h7.84c-.24 1.84-.853 3.187-1.787 4.133-1.147 1.147-2.933 2.4-6.053 2.4-4.827 0-8.6-3.893-8.6-8.72s3.773-8.72 8.6-8.72c2.6 0 4.507 1.027 5.907 2.347l2.307-2.307C18.747 1.44 16.133 0 12.48 0 5.867 0 .307 5.387.307 12s5.56 12 12.173 12c3.573 0 6.267-1.173 8.373-3.36 2.16-2.16 2.84-5.213 2.84-7.667 0-.76-.053-1.467-.173-2.053H12.48z" />
                </svg>
              </button>
              <button
                type="button"
                className="w-full inline-flex justify-center py-2 px-4 border border-gray-300 rounded-md shadow-sm bg-white text-sm font-medium text-primary hover:bg-gray-50"
              >
                <span className="sr-only">Sign up with Facebook</span>
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                  <path fillRule="evenodd" d="M22 12c0-5.523-4.477-10-10-10S2 6.477 2 12c0 4.991 3.657 9.128 8.438 9.878v-6.987h-2.54V12h2.54V9.797c0-2.506 1.492-3.89 3.777-3.89 1.094 0 2.238.195 2.238.195v2.46h-1.26c-1.243 0-1.63.771-1.63 1.562V12h2.773l-.443 2.89h-2.33v6.988C18.343 21.128 22 16.991 22 12z" clipRule="evenodd" />
                </svg>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default RegisterPage;