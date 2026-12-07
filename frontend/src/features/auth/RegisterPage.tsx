import { zodResolver } from '@hookform/resolvers/zod';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { Link, useNavigate } from 'react-router-dom';
import { z } from 'zod';
import { Alert } from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { ApiClientError } from '../../lib/api/client';
import { useAuth } from './auth-context';

const registerSchema = z
  .object({
    nombre_completo: z.string().min(3, 'Ingresa al menos 3 caracteres.'),
    email: z.string().email('Ingresa un correo electrónico válido.'),
    password: z.string().min(8, 'La contraseña debe tener al menos 8 caracteres.'),
    rol: z.enum(['visitante', 'prestador']),
    nombre_comercial: z.string().optional(),
    distrito: z.string().optional(),
    telefono_contacto: z.string().optional(),
    direccion_referencia: z.string().optional(),
    descripcion: z.string().optional(),
    consentimiento_publicacion: z.boolean().default(false),
  })
  .superRefine((data, ctx) => {
    if (data.rol === 'prestador') {
      if (!data.nombre_comercial?.trim()) {
        ctx.addIssue({
          code: z.ZodIssueCode.custom,
          path: ['nombre_comercial'],
          message: 'El nombre comercial es obligatorio para prestadores.',
        });
      }
      if (!data.distrito?.trim()) {
        ctx.addIssue({
          code: z.ZodIssueCode.custom,
          path: ['distrito'],
          message: 'Indica tu distrito en Apurímac.',
        });
      }
    }
  });

type RegisterFormValues = z.infer<typeof registerSchema>;

export function RegisterPage() {
  const { register: registerAccount } = useAuth();
  const navigate = useNavigate();
  const [serverError, setServerError] = useState<string | null>(null);

  const {
    register,
    watch,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterFormValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      rol: 'visitante',
      consentimiento_publicacion: false,
    },
  });

  const selectedRole = watch('rol');

  const onSubmit = async (values: RegisterFormValues) => {
    setServerError(null);
    try {
      const user = await registerAccount({
        ...values,
        consentimiento_publicacion: values.consentimiento_publicacion,
      });
      navigate(user.rol === 'prestador' ? '/panel-prestador' : '/asistente');
    } catch (err) {
      setServerError(
        err instanceof ApiClientError
          ? err.message
          : 'No pudimos completar el registro. Intenta nuevamente.',
      );
    }
  };

  return (
    <main className="mx-auto max-w-xl px-4 py-10 sm:px-6">
      <Card className="p-6 sm:p-8">
        <div className="mb-6">
          <h1 className="text-2xl font-extrabold text-piedra-900">Crear cuenta en Rutas Vivas</h1>
          <p className="mt-1 text-sm text-piedra-800/80">
            Elige tu rol para explorar Apurímac o publicar servicios turísticos locales.
          </p>
        </div>

        {serverError ? (
          <Alert tone="error" className="mb-5">
            {serverError}
          </Alert>
        ) : null}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
          <fieldset>
            <legend className="mb-2 text-sm font-semibold text-piedra-900">Tipo de cuenta</legend>
            <div className="grid grid-cols-2 gap-3">
              <label
                className={`flex cursor-pointer flex-col rounded-xl border p-3.5 transition-colors ${
                  selectedRole === 'visitante'
                    ? 'border-ampay-700 bg-ampay-50 text-ampay-900'
                    : 'border-piedra-200 bg-white'
                }`}
              >
                <input type="radio" value="visitante" className="sr-only" {...register('rol')} />
                <span className="text-sm font-bold">Visitante</span>
                <span className="mt-0.5 text-xs text-piedra-800/80">
                  Planifica rutas, guarda favoritos y consulta IA
                </span>
              </label>

              <label
                className={`flex cursor-pointer flex-col rounded-xl border p-3.5 transition-colors ${
                  selectedRole === 'prestador'
                    ? 'border-ampay-700 bg-ampay-50 text-ampay-900'
                    : 'border-piedra-200 bg-white'
                }`}
              >
                <input type="radio" value="prestador" className="sr-only" {...register('rol')} />
                <span className="text-sm font-bold">Prestador local</span>
                <span className="mt-0.5 text-xs text-piedra-800/80">
                  Publica guías, hospedajes, cocina o experiencias
                </span>
              </label>
            </div>
          </fieldset>

          <div>
            <label htmlFor="reg-name" className="mb-1 block text-sm font-semibold text-piedra-900">
              Nombre completo
            </label>
            <input
              id="reg-name"
              type="text"
              className="w-full rounded-xl border border-piedra-200 px-3.5 py-2.5 text-sm"
              placeholder="Ej. Lucía Quispe Huamán"
              {...register('nombre_completo')}
            />
            {errors.nombre_completo ? (
              <p className="mt-1 text-xs text-red-700">{errors.nombre_completo.message}</p>
            ) : null}
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label htmlFor="reg-email" className="mb-1 block text-sm font-semibold text-piedra-900">
                Correo electrónico
              </label>
              <input
                id="reg-email"
                type="email"
                className="w-full rounded-xl border border-piedra-200 px-3.5 py-2.5 text-sm"
                placeholder="correo@ejemplo.pe"
                {...register('email')}
              />
              {errors.email ? (
                <p className="mt-1 text-xs text-red-700">{errors.email.message}</p>
              ) : null}
            </div>

            <div>
              <label htmlFor="reg-pass" className="mb-1 block text-sm font-semibold text-piedra-900">
                Contraseña (mín. 8 caracteres)
              </label>
              <input
                id="reg-pass"
                type="password"
                className="w-full rounded-xl border border-piedra-200 px-3.5 py-2.5 text-sm"
                placeholder="••••••••"
                {...register('password')}
              />
              {errors.password ? (
                <p className="mt-1 text-xs text-red-700">{errors.password.message}</p>
              ) : null}
            </div>
          </div>

          {selectedRole === 'prestador' ? (
            <div className="space-y-4 rounded-2xl border border-piedra-200 bg-piedra-50 p-4">
              <p className="text-sm font-bold text-piedra-900">Perfil comercial del prestador</p>

              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <label
                    htmlFor="reg-biz"
                    className="mb-1 block text-sm font-semibold text-piedra-900"
                  >
                    Nombre comercial *
                  </label>
                  <input
                    id="reg-biz"
                    type="text"
                    className="w-full rounded-xl border border-piedra-200 bg-white px-3.5 py-2 text-sm"
                    placeholder="Ej. Apurímac Expediciones"
                    {...register('nombre_comercial')}
                  />
                  {errors.nombre_comercial ? (
                    <p className="mt-1 text-xs text-red-700">{errors.nombre_comercial.message}</p>
                  ) : null}
                </div>

                <div>
                  <label
                    htmlFor="reg-distrito"
                    className="mb-1 block text-sm font-semibold text-piedra-900"
                  >
                    Distrito *
                  </label>
                  <input
                    id="reg-distrito"
                    type="text"
                    className="w-full rounded-xl border border-piedra-200 bg-white px-3.5 py-2 text-sm"
                    placeholder="Ej. Abancay, Tamburco, Pacucha"
                    {...register('distrito')}
                  />
                  {errors.distrito ? (
                    <p className="mt-1 text-xs text-red-700">{errors.distrito.message}</p>
                  ) : null}
                </div>
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <label
                    htmlFor="reg-phone"
                    className="mb-1 block text-sm font-semibold text-piedra-900"
                  >
                    Teléfono de contacto
                  </label>
                  <input
                    id="reg-phone"
                    type="text"
                    className="w-full rounded-xl border border-piedra-200 bg-white px-3.5 py-2 text-sm"
                    placeholder="+51 983 ..."
                    {...register('telefono_contacto')}
                  />
                </div>
                <div>
                  <label
                    htmlFor="reg-address"
                    className="mb-1 block text-sm font-semibold text-piedra-900"
                  >
                    Dirección referencial
                  </label>
                  <input
                    id="reg-address"
                    type="text"
                    className="w-full rounded-xl border border-piedra-200 bg-white px-3.5 py-2 text-sm"
                    placeholder="Jr. / Av. ..."
                    {...register('direccion_referencia')}
                  />
                </div>
              </div>

              <label className="flex items-start gap-2.5 text-xs text-piedra-800">
                <input
                  type="checkbox"
                  className="mt-0.5 h-4 w-4 rounded border-piedra-200 text-ampay-700"
                  {...register('consentimiento_publicacion')}
                />
                <span>
                  Autorizo explícitamente a <strong>RUTAS VIVAS AI</strong> publicar mi teléfono,
                  correo y dirección referencial junto a mis servicios turísticos.
                </span>
              </label>
            </div>
          ) : null}

          <Button type="submit" className="w-full" isLoading={isSubmitting}>
            Crear cuenta
          </Button>
        </form>

        <p className="mt-5 text-center text-sm text-piedra-800/80">
          ¿Ya tienes cuenta?{' '}
          <Link to="/login" className="font-semibold text-ampay-700 hover:underline">
            Inicia sesión
          </Link>
        </p>
      </Card>
    </main>
  );
}
