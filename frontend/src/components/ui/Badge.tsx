import type { ReactNode } from 'react';

export type BadgeVariant = 'ampay' | 'terracota' | 'ocre' | 'neutral' | 'ai';

const VARIANT_CLASSES: Record<BadgeVariant, string> = {
  ampay: 'bg-ampay-50 text-ampay-800 border-ampay-100',
  terracota: 'bg-terracota-50 text-terracota-700 border-terracota-100',
  ocre: 'bg-ocre-100 text-ocre-700 border-amber-200',
  neutral: 'bg-piedra-100 text-piedra-800 border-piedra-200',
  ai: 'bg-emerald-900 text-amber-200 border-emerald-700',
};

interface BadgeProps {
  children: ReactNode;
  variant?: BadgeVariant;
  className?: string;
}

export function Badge({ children, variant = 'neutral', className = '' }: BadgeProps) {
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-semibold tracking-tight ${VARIANT_CLASSES[variant]} ${className}`}
    >
      {children}
    </span>
  );
}
