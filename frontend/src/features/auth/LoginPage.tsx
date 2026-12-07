import { zodResolver } from '@hookform/resolvers/zod';
import { Mountain } from 'lucide-react';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { z } from 'zod';
import { Alert } from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { ApiClientError } from '../../lib/api/client';
import { useAuth } from './auth-context';

const loginSchema = z.object({
  email: z.string().email('Ingresa un correo electrónico válido.'),
  password: z.string().min(1, 'Ingresa tu contraseña.'),
});

type LoginFormValues = z.infer<typeof loginSchema>;

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [serverError, setServerError] = useState<string | null>(null);

  const from = (location.state as { from?: string } | null)?.from ?? '/';

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
  });

  const onSubmit = async (values: LoginFormValues) => {
    setServerError(null);
    try {
      const user = await login(values);
      if (user.rol === 'prestador' && from === '/') {
        navigate('/panel-prestador');
      } else {
        navigate(from);
      }
    } catch (err) {
      setServerError(
        err instanceof ApiClientError
          ? err.message
          : 'No se pudo iniciar sesión. Verifica tus datos.',
      );
    }
  };

  const fillDemoCredentials = (email: string, password: string) => {
    setValue('email', email, { shouldValidate: true });
    setValue('password', password, { shouldValidate: true });
  };

  return (
    <main className="mx-auto max-w-md px-4 py-12 sm:px-6">
      <Card className="p-6 sm:p-8">
        <div className="mb-6 text-center">
          <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-ampay-700 text-white">
            <Mountain className="h-6 w-6" aria-hidden="true" />
          </div>
          <h1 className="text-2xl font-extrabold text-piedra-900">Iniciar sesión</h1>
          <p className="mt-1 text-sm text-piedra-800/80">
            Accede a tu planificador, favoritos y asistente RUTAS AI
          </p>
        </div>

        {serverError ? (
          <Alert tone="error" className="mb-5">
            {serverError}
          </Alert>
        ) : null}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
          <div>
            <label htmlFor="login-email" className="mb-1.5 block text-sm font-semibold text-piedra-900">
              Correo electrónico
            </label>
            <input
              id="login-email"
              type="email"
              autoComplete="email"
              className="w-full rounded-xl border border-piedra-200 bg-white px-3.5 py-2.5 text-sm text-piedra-900"
              placeholder="visitante@rutasvivas.pe"
              {...register('email')}
            />
            {errors.email ? (
              <p className="mt-1 text-xs font-medium text-red-700">{errors.email.message}</p>
            ) : null}
          </div>

          <div>
            <label htmlFor="login-password" className="mb-1.5 block text-sm font-semibold text-piedra-900">
              Contraseña
            </label>
            <input
              id="login-password"
              type="password"
              autoComplete="current-password"
              className="w-full rounded-xl border border-piedra-200 bg-white px-3.5 py-2.5 text-sm text-piedra-900"
              placeholder="••••••••"
              {...register('password')}
            />
            {errors.password ? (
              <p className="mt-1 text-xs font-medium text-red-700">{errors.password.message}</p>
            ) : null}
          </div>

          <Button type="submit" className="w-full" isLoading={isSubmitting}>
            Ingresar
          </Button>
        </form>

        <div className="mt-6 rounded-xl border border-piedra-200 bg-piedra-50 p-3.5">
          <p className="mb-2 text-xs font-bold uppercase tracking-wide text-piedra-800/75">
            Cuentas demo rápidas (datos de prueba)
          </p>
          <div className="flex flex-wrap gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => fillDemoCredentials('visitante@rutasvivas.pe', 'DemoUser2026!')}
            >
              Demo Visitante
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={() => fillDemoCredentials('prestador@rutasvivas.pe', 'DemoUser2026!')}
            >
              Demo Prestador
            </Button>
          </div>
        </div>

        <p className="mt-6 text-center text-sm text-piedra-800/80">
          ¿Aún no tienes cuenta?{' '}
          <Link to="/register" className="font-semibold text-ampay-700 hover:underline">
            Regístrate aquí
          </Link>
        </p>
      </Card>
    </main>
  );
}
