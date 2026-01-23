'use client';

import { FeedbackProvider } from './context/feedback-context';
import { ReactNode } from 'react';

export default function Providers({ children }: { children: ReactNode }) {
  return (
    <FeedbackProvider>
      {children}
    </FeedbackProvider>
  );
}