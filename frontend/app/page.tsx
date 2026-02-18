'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Service } from '../lib/types';
import { getPublicServices } from '../lib/api';
import { ServiceCards } from './components/home/service-cards';
import { WaterlessWash } from './components/home/waterless-wash';
import { BannerCarousel } from './components/home/banner-carousel';
import { MembershipSlider } from './components/home/membership-slider';
import { Testimonials } from './components/home/testimonials';
import LayoutWrapper from './components/layout/layout-wrapper';
import Navbar from '../components/Navbar';

export default function HomePage() {
  const router = useRouter();
  const [selectedService, setSelectedService] = useState<Service | null>(null);
  const [initialDataLoaded, setInitialDataLoaded] = useState(false);

  useEffect(() => {
    // Preload both services and any required data for testimonials
    const preloadData = async () => {
      try {
        // Load services data
        await getPublicServices();

        // Both services and testimonials data are now preloaded
        // The individual components will use cached data
        setInitialDataLoaded(true);
      } catch (error) {
        console.error('Error preloading data:', error);
        setInitialDataLoaded(true); // Still allow page to render even if preload fails
      }
    };

    preloadData();
  }, []);

  const handleServiceSelect = (service: Service, multiSelect?: boolean) => {
    // According to clarification, other services remain available for selection (multi-select allowed)
    if (multiSelect) {
      // For multi-select, we might want to manage multiple selected services
      // For now, just update the selected service for navigation purposes
      setSelectedService(service);

      // Navigate to service-specific customization page using the service slug
      router.push(`/services/${service.slug}`);
    } else {
      setSelectedService(service);
      router.push(`/services/${service.slug}`);
    }
  };

  const handleBannerClick = (banner: any) => {
    router.push(banner.ctaLink);
  };

  const handlePackageSelect = (pkg: any) => {
    router.push('/packages');
  };

  const handleMembershipSelect = (plan: any) => {
    router.push('/membership');
  };

  return (
    <LayoutWrapper>
      <Navbar />
      <div className="min-h-screen bg-background"> {/* Removed padding to eliminate gap between navbar and carousel */}
        {/* Banner Carousel - added small negative top margin to eliminate minimal gap */}
        <div className="-mt-1 w-full">
          <BannerCarousel onBannerClick={handleBannerClick} />
        </div>

        {/* Service Cards - 4 core services above the fold */}
        <div className="px-4 py-6 bg-secondary text-black rounded-xl">
          <h2 className="text-lg font-bold mb-4">Services</h2>
          <ServiceCards onServiceSelect={handleServiceSelect} />
        </div>

        {/* Waterless Wash Highlight */}
        <div className="px-4 py-6">
          <WaterlessWash onServiceSelect={handleServiceSelect} />
        </div>

        {/* Membership Section */}
        <div className="px-4 py-6">
          <MembershipSlider onMembershipSelect={handleMembershipSelect} />
        </div>

        {/* Customer Testimonials */}
        <Testimonials />
      </div>
    </LayoutWrapper>
  )
}