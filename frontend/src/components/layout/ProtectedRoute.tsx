import type { ReactNode } from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../features/auth/auth-context';
import type { UserRole } from '../../types/auth';
import { Alert } from '../ui/Alert';
import { Skeleton } from '../ui/Skeleton';

interface ProtectedRouteProps {
  children: ReactNode;
  allowedRoles?: UserRole[];
}

export function ProtectedRoute({ children, allowedRoles }: ProtectedRouteProps) {
  const { user, isLoading } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-12">
        <Skeleton className="mb-4 h-10 w-64" />
        <Skeleton className="h-48 w-full" />
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.rol)) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-12">
        <Alert tone="error" title="Acceso restringido">
          Esta sección requiere rol de {allowedRoles.join(' o ')}. Tu cuenta actual tiene rol{' '}
          <strong>{user.rol}</strong>.
        </Alert>
      </div>
    );
  }

  return <>{children}</>;
}
