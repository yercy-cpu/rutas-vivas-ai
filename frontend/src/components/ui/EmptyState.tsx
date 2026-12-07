import { Compass } from 'lucide-react';
import type { ReactNode } from 'react';

interface EmptyStateProps {
  title: string;
  description: string;
  action?: ReactNode;
}

export function EmptyState({ title, description, action }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center rounded-2xl border border-dashed border-piedra-200 bg-white px-6 py-12 text-center">
      <div className="mb-3 rounded-full bg-ampay-50 p-3 text-ampay-700">
        <Compass className="h-7 w-7" aria-hidden="true" />
      </div>
      <h3 className="text-lg font-bold text-piedra-900">{title}</h3>
      <p className="mt-1 max-w-md text-sm text-piedra-800/80">{description}</p>
      {action ? <div className="mt-5">{action}</div> : null}
    </div>
  );
}
