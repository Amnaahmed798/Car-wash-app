'use client';

import { MembershipPlan } from '../../../lib/types';
import { membershipPlans } from '../../../lib/data';
import { cn } from '../../../lib/utils';
import { motion } from 'framer-motion';
import { useState, useEffect } from 'react';
import Link from 'next/link';

interface MembershipSliderProps {
  onMembershipSelect?: (plan: MembershipPlan) => void;
}

export function MembershipSlider({ onMembershipSelect }: MembershipSliderProps) {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isPaused, setIsPaused] = useState(true); // paused until hover

  const handleClick = (plan: MembershipPlan) => {
    onMembershipSelect?.(plan);
  };

  // Auto rotate ONLY when hovered
  useEffect(() => {
    if (membershipPlans.length <= 1 || isPaused) return;

    const interval = setInterval(() => {
      setCurrentIndex(prev =>
        prev === membershipPlans.length - 1 ? 0 : prev + 1
      );
    }, 3000);

    return () => clearInterval(interval);
  }, [isPaused]);

  return (
    <div
      className="pb-4"
      onMouseEnter={() => setIsPaused(false)}
      onMouseLeave={() => setIsPaused(true)}
    >
      <h2 className="text-lg font-bold mb-3">Membership Plans</h2>

      {/* Fixed card container */}
      <div className="relative w-full min-h-[300px] overflow-hidden">
        <motion.div
          className="flex w-full"
          animate={{ x: `-${currentIndex * 100}%` }}
          transition={{ duration: 0.4, ease: 'easeInOut' }}
        >
          {membershipPlans.map((plan) => (
            <div
              key={plan.id}
              className={`min-w-full bg-white rounded-xl shadow-lg p-6 cursor-pointer hover:shadow-xl ${
                currentIndex === membershipPlans.findIndex(p => p.id === plan.id)
                  ? 'bg-primary text-white'
                  : ''
              } transition-all duration-200`}
              onClick={() => handleClick(plan)}
              role="button"
              tabIndex={0}
            >
              <div className={`flex flex-col h-full ${
                currentIndex === membershipPlans.findIndex(p => p.id === plan.id)
                  ? 'text-white'
                  : 'text-gray-900'
              } transition-colors`}>
                <div className="flex items-center justify-between mb-4">
                  <h3 className={`font-bold text-xl ${
                    currentIndex === membershipPlans.findIndex(p => p.id === plan.id)
                      ? 'text-white'
                      : 'text-primary'
                  } transition-colors`}>
                    {plan.planName.replace(' Clean', '')}
                  </h3>
                  <div className={`px-3 py-1 rounded-full text-sm font-bold ${
                    currentIndex === membershipPlans.findIndex(p => p.id === plan.id)
                      ? 'bg-secondary text-primary'
                      : 'bg-secondary text-primary'
                  } transition-colors`}>
                    SAR {plan.price}/{plan.billingCycle}
                  </div>
                </div>

                <div className="flex-1">
                  <ul className="space-y-2 mb-4">
                    {plan.benefits.map((benefit, idx) => (
                      <li key={idx} className={`flex items-center text-base ${
                        currentIndex === membershipPlans.findIndex(p => p.id === plan.id)
                          ? 'text-white'
                          : 'text-gray-900'
                      } transition-colors`}>
                        <span className={`mr-2 text-lg text-green-500 ${
                          currentIndex === membershipPlans.findIndex(p => p.id === plan.id)
                            ? 'text-white'
                            : 'text-green-500'
                        } transition-colors`}>✓</span>
                        {benefit}
                      </li>
                    ))}
                  </ul>

                  <div className={`pt-3 border-t ${
                    currentIndex === membershipPlans.findIndex(p => p.id === plan.id)
                      ? 'border-white'
                      : 'border-gray-200'
                  } transition-colors`}>
                    <h4 className={`text-sm font-semibold mb-2 ${
                      currentIndex === membershipPlans.findIndex(p => p.id === plan.id)
                        ? 'text-white'
                        : 'text-gray-900'
                    } transition-colors`}>
                      Included Benefits:
                    </h4>
                    <ul className="space-y-1">
                      {plan.features.map((feature, idx) => (
                        <li
                          key={idx}
                          className={`text-xs flex items-center ${
                            currentIndex === membershipPlans.findIndex(p => p.id === plan.id)
                              ? 'text-white'
                              : 'text-gray-600'
                          } transition-colors`}
                        >
                          <span className={`mr-1 ${
                            currentIndex === membershipPlans.findIndex(p => p.id === plan.id)
                              ? 'text-white'
                              : 'text-gray-600'
                          } transition-colors`}>•</span>
                          {feature}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>

                <Link href={`/membership#${plan.id}`} className="mt-auto block">
                  <button className={`w-full py-3 rounded-lg font-bold ${
                    currentIndex === membershipPlans.findIndex(p => p.id === plan.id)
                      ? 'bg-secondary text-primary'
                      : 'bg-secondary text-primary'
                  } transition-colors`}>
                    View Details
                  </button>
                </Link>
              </div>
            </div>
          ))}
        </motion.div>
      </div>

      {/* Navigation dots */}
      <div className="flex justify-center mt-4 space-x-2">
        {membershipPlans.map((_, index) => (
          <button
            key={index}
            className={cn(
              'w-3 h-3 rounded-full',
              index === currentIndex ? 'bg-secondary' : 'bg-gray-300'
            )}
            onClick={() => setCurrentIndex(index)}
            aria-label={`Go to plan ${index + 1}`}
          />
        ))}
      </div>
    </div>
  );
}

