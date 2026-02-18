'use client';

import { useState, useEffect } from 'react';
import LayoutWrapper from '../components/layout/layout-wrapper';

export default function MembershipPage() {
  const [selectedPlan, setSelectedPlan] = useState<string | null>(null);
  const [selectedDuration, setSelectedDuration] = useState<number | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [showSuccessModal, setShowSuccessModal] = useState(false);
  const [successMessage, setSuccessMessage] = useState('');
  const [showErrorModal, setShowErrorModal] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');

  // Handle URL hash to select plan from home page
  useEffect(() => {
    const hash = window.location.hash.replace('#', '');
    if (hash) {
      // Set the selected plan based on the hash
      if (hash === 'silver' || hash === 'gold' || hash === 'platinum') {
        setSelectedPlan(hash);
      }
    }
  }, []);

  // Scroll to selected plan when it changes
  useEffect(() => {
    if (selectedPlan) {
      // Add a small delay to ensure the DOM is updated
      setTimeout(() => {
        const element = document.getElementById(`plan-${selectedPlan}`);
        if (element) {
          element.scrollIntoView({ behavior: 'smooth', block: 'center' });
          // Add a visual highlight effect
          element.classList.add('ring-2', 'ring-primary');
          setTimeout(() => {
            element.classList.remove('ring-2', 'ring-primary');
          }, 2000);
        }
      }, 100);
    }
  }, [selectedPlan]);

  // Function to get plan price in number format
  const getPlanPrice = (planId: string): number => {
    switch (planId) {
      case 'silver': return 89;
      case 'gold': return 149;
      case 'platinum': return 199;
      default: return 0;
    }
  };

  // Function to calculate total price with discount
  const calculateTotalPrice = (): string => {
    if (!selectedPlan || !selectedDuration) return 'SAR 0';

    const planPrice = getPlanPrice(selectedPlan);
    const months = selectedDuration;
    let discountPercentage = 0;

    // Apply discount based on duration
    if (selectedDuration === 3) {
      discountPercentage = 10; // Save 10% for 3 months
    } else if (selectedDuration === 6) {
      discountPercentage = 20; // Save 20% for 6 months
    }

    const totalPrice = planPrice * months * (1 - discountPercentage / 100);
    return `SAR ${totalPrice.toFixed(2)}`;
  };

  const handleContinue = async () => {
    if (selectedPlan && selectedDuration) {
      setIsProcessing(true);
      try {
        // Check if user is authenticated
        const token = localStorage.getItem('access_token');
        if (!token) {
          // If not authenticated, show modal with option to login
          setErrorMessage('Please sign in to purchase a membership.');
          setShowErrorModal(true);
          return;
        }

        // Store the selected plan and duration in localStorage for the checkout page
        localStorage.setItem('selectedMembershipPlan', selectedPlan);
        localStorage.setItem('selectedMembershipDuration', selectedDuration.toString());
        localStorage.setItem('selectedMembershipPrice', calculateTotalPrice());

        // Navigate to the checkout page
        window.location.href = '/membership/checkout';
      } catch (error) {
        console.error('Error preparing checkout:', error);
        setErrorMessage('An error occurred. Please try again.');
        setShowErrorModal(true);
      } finally {
        setIsProcessing(false);
      }
    }
  };

  // Mock membership plans
  const membershipPlans = [
    {
      id: 'silver',
      name: 'Silver Plan',
      price: 'SAR 89',
      period: 'per month',
      benefits: ['10% discount on ALL services', 'Standard priority booking', 'Free cancellation up to 4 hours', 'Basic service access', 'Loyalty points multiplier (1.2x)'],
    },
    {
      id: 'gold',
      name: 'Gold Plan',
      price: 'SAR 149',
      period: 'per month',
      benefits: ['20% discount on ALL services', 'High priority booking', 'Free cancellation up to 2 hours', 'Extended service access', 'Loyalty points multiplier (1.5x)', 'Complimentary basic add-ons'],
    },
    {
      id: 'platinum',
      name: 'Platinum Plan',
      price: 'SAR 199',
      period: 'per month',
      benefits: ['30% discount on ALL services', 'Highest priority booking', 'Free cancellation anytime', 'Premium service access', 'Loyalty points multiplier (2x)', 'Complimentary premium add-ons', 'Quarterly service assessments', 'Early access to new services', 'Personal service advisor'],
    },
  ];

  return (
    <LayoutWrapper>
      <div className="min-h-screen bg-gradient-to-b from-blue-50 via-white to-gray-50 pt-4">
        <div className="container mx-auto px-4">
          <h1 className="text-2xl font-bold mb-2">Membership Plans</h1>
          <p className="text-gray-600 mb-6">Choose a plan that works best for you</p>

          <div className="flex overflow-x-auto space-x-4 pb-4 hide-scrollbar -mx-4 px-4">
            {membershipPlans.map((plan) => (
              <div
                key={plan.id}
                id={`plan-${plan.id}`}
                className={`flex-shrink-0 w-72 rounded-xl shadow-lg p-4 min-w-[288px] cursor-pointer ${
                  selectedPlan === plan.id
                    ? 'bg-primary text-white shadow-xl'
                    : 'bg-white shadow-md'
                }`}
                onClick={() => setSelectedPlan(plan.id)}
              >
                <div className="flex flex-col">
                  <div className="flex items-center justify-between">
                    <h3 className={`font-bold text-lg ${
                      selectedPlan === plan.id ? 'text-white' : 'text-primary'
                    }`}>
                      {plan.name.replace(' Member', '')}
                    </h3>
                    <div className={`${
                      selectedPlan === plan.id ? 'bg-white text-primary' : 'bg-secondary text-primary'
                    } px-2 py-1 rounded-full text-xs font-bold`}>
                      {plan.price}/{plan.period}
                    </div>
                  </div>

                  <div className="mt-3">
                    <ul className="space-y-1">
                      {plan.benefits.map((benefit, idx) => (
                        <li key={idx} className={`flex items-center text-sm ${
                          selectedPlan === plan.id ? 'text-white' : ''
                        }`}>
                          <span className="mr-2 text-green-500">✓</span>
                          {benefit}
                        </li>
                      ))}
                    </ul>
                  </div>

                  <div className="mt-4 pt-3 border-t border-gray-100">
                    <h4 className={`text-sm font-semibold ${
                      selectedPlan === plan.id ? 'text-white' : 'text-gray-700'
                    }`}>
                      Included Benefits:
                    </h4>
                    <ul className="mt-1 space-y-1">
                      {plan.id === 'silver' && (
                        <>
                          <li className={`text-xs flex items-center ${
                            selectedPlan === plan.id ? 'text-white' : 'text-gray-600'
                          }`}>
                            <span className="mr-1">•</span>
                            10% discount on all services
                          </li>
                          <li className={`text-xs flex items-center ${
                            selectedPlan === plan.id ? 'text-white' : 'text-gray-600'
                          }`}>
                            <span className="mr-1">•</span>
                            Standard priority booking
                          </li>
                        </>
                      )}
                      {plan.id === 'gold' && (
                        <>
                          <li className={`text-xs flex items-center ${
                            selectedPlan === plan.id ? 'text-white' : 'text-gray-600'
                          }`}>
                            <span className="mr-1">•</span>
                            20% discount on all services
                          </li>
                          <li className={`text-xs flex items-center ${
                            selectedPlan === plan.id ? 'text-white' : 'text-gray-600'
                          }`}>
                            <span className="mr-1">•</span>
                            High priority booking
                          </li>
                        </>
                      )}
                      {plan.id === 'platinum' && (
                        <>
                          <li className={`text-xs flex items-center ${
                            selectedPlan === plan.id ? 'text-white' : 'text-gray-600'
                          }`}>
                            <span className="mr-1">•</span>
                            30% discount on all services
                          </li>
                          <li className={`text-xs flex items-center ${
                            selectedPlan === plan.id ? 'text-white' : 'text-gray-600'
                          }`}>
                            <span className="mr-1">•</span>
                            Highest priority booking
                          </li>
                        </>
                      )}
                    </ul>
                  </div>

                </div>
              </div>
            ))}
          </div>

          {/* Subscription Duration Card */}
          <div className="fixed bottom-20 left-4 right-4 z-40 bg-gradient-to-br from-primary/10 to-secondary/10 rounded-2xl shadow-xl p-5 border-2 border-primary/20">
            <h3 className="text-base font-bold text-center mb-4 text-gray-900">Select Duration</h3>

            <div className="space-y-2 mb-4">
              <div
                className={`flex items-center justify-between p-3 rounded-xl cursor-pointer transition-all transform ${
                  selectedDuration === 1
                    ? 'bg-primary text-white shadow-lg scale-105'
                    : 'bg-white hover:bg-gray-50 hover:shadow-md'
                }`}
                onClick={() => setSelectedDuration(1)}
              >
                <div>
                  <p className="text-sm font-bold">1 Month</p>
                </div>
                <div className="flex items-center">
                  <span className={`${selectedDuration === 1 ? 'text-white' : 'text-primary'} font-bold text-sm`}>100%</span>
                </div>
              </div>

              <div
                className={`flex items-center justify-between p-3 rounded-xl cursor-pointer transition-all transform ${
                  selectedDuration === 3
                    ? 'bg-primary text-white shadow-lg scale-105'
                    : 'bg-white hover:bg-gray-50 hover:shadow-md'
                }`}
                onClick={() => setSelectedDuration(3)}
              >
                <div>
                  <p className="text-sm font-bold">3 Months</p>
                  <p className={`text-xs ${selectedDuration === 3 ? 'text-white' : 'text-gray-600'}`}>Save 10%</p>
                </div>
                <div className="flex items-center">
                  <span className={`${selectedDuration === 3 ? 'text-white' : 'text-primary'} font-bold text-sm`}>90%</span>
                  <span className={`ml-1 ${selectedDuration === 3 ? 'text-white' : 'text-green-600'} text-xs font-bold`}>✓ Save 10%</span>
                </div>
              </div>

              <div
                className={`flex items-center justify-between p-3 rounded-xl cursor-pointer transition-all transform ${
                  selectedDuration === 6
                    ? 'bg-primary text-white shadow-lg scale-105'
                    : 'bg-white hover:bg-gray-50 hover:shadow-md'
                }`}
                onClick={() => setSelectedDuration(6)}
              >
                <div>
                  <p className="text-sm font-bold">6 Months</p>
                  <p className={`text-xs ${selectedDuration === 6 ? 'text-white' : 'text-gray-600'}`}>Best Value!</p>
                </div>
                <div className="flex items-center">
                  <span className={`${selectedDuration === 6 ? 'text-white' : 'text-primary'} font-bold text-sm`}>80%</span>
                  <span className={`ml-1 ${selectedDuration === 6 ? 'text-white' : 'text-green-600'} text-xs font-bold`}>✓ Save 20%</span>
                </div>
              </div>
            </div>

            <div className="flex items-center justify-between gap-3">
              <button
                className={`flex-1 py-3 rounded-lg font-bold transition-colors ${
                  selectedPlan && selectedDuration && !isProcessing
                    ? 'bg-secondary text-primary hover:bg-secondary/80 hover:text-secondary'
                    : 'bg-gray-300 text-gray-500 cursor-not-allowed'
                }`}
                disabled={!selectedPlan || !selectedDuration || isProcessing}
                onClick={handleContinue}
              >
                {isProcessing ? 'Processing...' : 'Continue'}
              </button>
              {selectedPlan && selectedDuration && (
                <div className="text-right min-w-[100px]">
                  <p className="text-sm text-gray-600">Total</p>
                  <p className="font-bold text-primary">{calculateTotalPrice()}</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Success modal component */}
      {showSuccessModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-2xl p-6 w-full max-w-sm">
            <div className="text-center">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <svg xmlns="http://www.w3.org/2000/svg" className="h-8 w-8 text-green-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
              </div>
              <h2 className="text-xl font-bold text-gray-900 mb-2">Payment Successful!</h2>
              <p className="text-gray-600 mb-6">{successMessage}</p>
              <button
                onClick={() => {
                  setShowSuccessModal(false);
                  // Redirect to profile page after closing modal
                  window.location.href = '/profile';
                }}
                className="w-full bg-primary text-white py-3 px-4 rounded-xl font-medium hover:bg-secondary transition-colors"
              >
                View Profile
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Error modal component */}
      {showErrorModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-2xl p-6 w-full max-w-sm">
            <div className="text-center">
              <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <svg xmlns="http://www.w3.org/2000/svg" className="h-8 w-8 text-red-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </div>
              <h2 className="text-xl font-bold text-gray-900 mb-2">{errorMessage.includes('sign in') ? 'Authentication Required' : 'Action Failed'}</h2>
              <p className="text-gray-600 mb-6">{errorMessage}</p>
              <div className="flex flex-col space-y-3">
                <button
                  onClick={() => {
                    setShowErrorModal(false);
                    if (errorMessage.includes('sign in')) {
                      window.location.href = '/login';
                    }
                  }}
                  className="w-full bg-primary text-white py-3 px-4 rounded-xl font-medium hover:bg-secondary transition-colors"
                >
                  {errorMessage.includes('sign in') ? 'Sign In' : 'Try Again'}
                </button>
                {errorMessage.includes('sign in') && (
                  <button
                    onClick={() => {
                      setShowErrorModal(false);
                      window.location.href = '/register';
                    }}
                    className="w-full bg-white text-primary py-3 px-4 rounded-xl font-medium border border-gray-300 hover:bg-gray-50 hover:text-primary transition-colors"
                  >
                    Create Account
                  </button>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

    </LayoutWrapper>
  );
}