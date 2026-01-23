'use client';

import { useState, useEffect } from 'react';
import { Service } from '../../../lib/types';
import { getPublicServices } from '../../../lib/api';
import { cn } from '../../../lib/utils';

interface WaterlessWashProps {
  onServiceSelect?: (service: Service) => void;
}

export function WaterlessWash({ onServiceSelect }: WaterlessWashProps) {
  const [waterlessService, setWaterlessService] = useState<Service | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchWaterlessService = async () => {
      try {
        const servicesData = await getPublicServices();
        if (servicesData && Array.isArray(servicesData)) {
          // Transform backend response to match frontend Service type
          const transformedServices = servicesData.map((service: any) => ({
            id: service.id ? service.id.toString() : '',
            slug: service.slug || service.name.toLowerCase().replace(/\s+/g, '-'),
            name: service.name || '',
            description: service.description || '',
            category: service.category || 'cleaning',
            icon: service.icon || '',
            is_active: service.is_active !== undefined ? service.is_active : true,
            created_at: service.created_at || new Date().toISOString(),
            updated_at: service.updated_at || new Date().toISOString(),
          }));

          // Find the waterless wash service
          const service = transformedServices.find((s: any) =>
            s.name.toLowerCase().includes('waterless') || s.slug === 'waterless-wash'
          );
          setWaterlessService(service || null);
        }
      } catch (err) {
        console.error('Error fetching waterless wash service:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchWaterlessService();
  }, []);

  if (loading || !waterlessService) {
    return null; // Don't render if loading or service not found
  }

  const handleClick = () => {
    if (onServiceSelect && waterlessService) {
      onServiceSelect(waterlessService);
    }
  };

  return (
    <div
      className="bg-gradient-to-r from-green-100 to-blue-50 rounded-xl p-4 border border-green-200 shadow-sm cursor-pointer"
      onClick={handleClick}
      role="button"
      tabIndex={0}
      aria-label={`${waterlessService.name} - ${waterlessService.description}`}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          handleClick();
        }
      }}
    >
      <div className="flex items-center">
        <div className="mr-4 flex-shrink-0">
          <div className="w-16 h-16 rounded-lg overflow-hidden bg-gray-200">
            <img
              src="/images/waterless-wash.jpg"
              alt={waterlessService.name}
              className="w-full h-full object-cover"
              onError={(e) => {
                // Fallback to a default image if the specific one fails
                (e.target as HTMLImageElement).src = '/images/service-default.jpg';
              }}
            />
          </div>
        </div>
        <div>
          <h3 className="font-bold text-green-800">{waterlessService.name}</h3>
          <p className="text-sm text-gray-600">{waterlessService.description}</p>
          <p className="text-xs text-green-600 mt-1">Eco-friendly wash option</p>
        </div>
      </div>
    </div>
  );
}