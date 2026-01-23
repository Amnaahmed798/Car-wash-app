'use client';

import { useState, useEffect } from 'react';
import { useFeedback } from '../../context/feedback-context';
import { Testimonial } from '../../../lib/types';
import { testimonials as defaultTestimonials } from '../../../lib/data';
import { motion, AnimatePresence } from 'framer-motion';

interface TestimonialsProps {
  testimonials?: Testimonial[];
}

export function Testimonials({ testimonials: propTestimonials }: TestimonialsProps) {
  const { testimonials: contextTestimonials } = useFeedback();
  const [allTestimonials, setAllTestimonials] = useState<Testimonial[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [startX, setStartX] = useState(0);
  const [endX, setEndX] = useState(0);

  useEffect(() => {
    // Combine prop testimonials (if any), context testimonials, and default testimonials
    const combinedTestimonials = [
      ...(propTestimonials || []),
      ...contextTestimonials,
      ...defaultTestimonials
    ];
    setAllTestimonials(combinedTestimonials);
  }, [propTestimonials, contextTestimonials]);

  const nextTestimonial = () => {
    setCurrentIndex((prev) => (prev === allTestimonials.length - 1 ? 0 : prev + 1));
  };

  const prevTestimonial = () => {
    setCurrentIndex((prev) => (prev === 0 ? allTestimonials.length - 1 : prev - 1));
  };

  const goToTestimonial = (index: number) => {
    setCurrentIndex(index);
  };

  // Touch handlers for swipe functionality
  const handleTouchStart = (e: React.TouchEvent) => {
    setStartX(e.touches[0].clientX);
  };

  const handleTouchEnd = (e: React.TouchEvent) => {
    setEndX(e.changedTouches[0].clientX);
    handleSwipe();
  };

  const handleSwipe = () => {
    if (startX - endX > 50) {
      // Swipe left - next testimonial
      nextTestimonial();
    } else if (endX - startX > 50) {
      // Swipe right - prev testimonial
      prevTestimonial();
    }
  };

  if (allTestimonials.length === 0) return null;

  const currentTestimonial = allTestimonials[currentIndex];

  return (
    <div className="px-4 py-6 bg-gray-50 rounded-xl">
      <h2 className="text-lg font-bold mb-4">What Our Customers Say</h2>

      <div
        className="relative overflow-hidden"
        onTouchStart={handleTouchStart}
        onTouchEnd={handleTouchEnd}
      >
        <AnimatePresence mode="wait">
          <motion.div
            key={currentTestimonial.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.3 }}
            className="bg-white p-4 rounded-lg shadow-sm border border-gray-200"
          >
            <div className="flex items-center mb-2">
              <div className="w-10 h-10 rounded-full bg-gray-300 overflow-hidden mr-3">
                {currentTestimonial.avatar ? (
                  <img
                    src={currentTestimonial.avatar}
                    alt={currentTestimonial.name}
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <div className="w-full h-full bg-gray-200 flex items-center justify-center text-gray-500 text-sm">
                    {currentTestimonial.name.charAt(0)}
                  </div>
                )}
              </div>
              <div>
                <h3 className="font-semibold text-sm text-gray-900">{currentTestimonial.name}</h3>
                <div className="flex items-center">
                  <div className="text-yellow-400 text-sm">
                    {'★'.repeat(currentTestimonial.rating)}
                    {'☆'.repeat(5 - currentTestimonial.rating)}
                  </div>
                </div>
              </div>
            </div>

            <p className="text-gray-600 text-sm mb-2">"{currentTestimonial.comment}"</p>

            <p className="text-xs text-gray-500">{currentTestimonial.date}</p>

            {currentTestimonial.images && currentTestimonial.images.length > 0 && (
              <div className="mt-2 grid grid-cols-2 gap-1">
                {currentTestimonial.images.slice(0, 2).map((image, idx) => (
                  <div key={idx} className="aspect-square">
                    <img
                      src={image}
                      alt={`Testimonial image ${idx + 1}`}
                      className="w-full h-full object-cover rounded"
                    />
                  </div>
                ))}
              </div>
            )}
          </motion.div>
        </AnimatePresence>

        {/* Navigation controls */}
        <div className="flex justify-between items-center mt-4">
          <button
            onClick={prevTestimonial}
            className="px-3 py-1 rounded-full bg-gray-200 text-gray-700 hover:bg-gray-300"
          >
            &larr;
          </button>

          <div className="flex space-x-1">
            {allTestimonials.map((_, index) => (
              <button
                key={index}
                onClick={() => goToTestimonial(index)}
                className={`w-2 h-2 rounded-full ${
                  index === currentIndex ? 'bg-secondary' : 'bg-gray-300'
                }`}
                aria-label={`Go to testimonial ${index + 1}`}
              />
            ))}
          </div>

          <button
            onClick={nextTestimonial}
            className="px-3 py-1 rounded-full bg-gray-200 text-gray-700 hover:bg-gray-300"
          >
            &rarr;
          </button>
        </div>
      </div>
    </div>
  );
}