import { zodResolver } from '@hookform/resolvers/zod';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Edit3, PlusCircle, Store, Upload } from 'lucide-react';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { z } from 'zod';
import { Alert } from '../../components/ui/Alert';
import { Badge } from '../../components/ui/Badge';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { EmptyState } from '../../components/ui/EmptyState';
import { Skeleton } from '../../components/ui/Skeleton';
import { ReferentialPriceBadge, TestDataBadge } from '../../components/ui/TrustBadges';
import { ApiClientError } from '../../lib/api/client';
import { destinationsApi } from '../../lib/api/destinations';
import { servicesApi } from '../../lib/api/services';
import type { ServiceItem } from '../../types/catalog';

const serviceSchema = z.object({
  nombre: z.string().min(4, 'El nombre debe tener al menos 4 caracteres.'),
  categoria: z.enum(['guia', 'hospedaje', 'restaurante', 'experiencia', 'transporte']),
  distrito: z.string().min(2, 'Indica el distrito.'),
  destino_id: z.string().optional(),
  descripcion: z.string().min(15, 'Describe el servicio con al menos 15 caracteres.'),
  precio_referencial: z.coerce.number().min(0, 'Debe ser un monto válido >= 0.'),
  unidad_precio: z.string().min(2, 'Indica la unidad (ej. por persona, por noche).'),
  horario_referencial: z.string().optional(),
  disponibilidad_referencial: z.string().optional(),
  fuente: z.string().min(3, 'Indica la fuente del dato.'),
  imagen_url: z.string().optional(),
  publicado: z.boolean().default(true),
  consentimiento_contacto_publico: z.boolean().default(false),
});

type ServiceFormValues = z.infer<typeof serviceSchema>;

export function ProviderPanelPage() {
  const queryClient = useQueryClient();
  const [editingService, setEditingService] = useState<ServiceItem | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [uploadingImage, setUploadingImage] = useState(false);

  const myServicesQuery = useQuery({
    queryKey: ['services', 'mine'],
    queryFn: () => servicesApi.list({ mine: true, page_size: 30 }),
  });

  const destinationsQuery = useQuery({
    queryKey: ['destinations', 'all-select'],
    queryFn: () => destinationsApi.list({ page: 1, page_size: 30 }),
  });

  const {
    register,
    handleSubmit,
    reset,
    setValue,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<ServiceFormValues>({
    resolver: zodResolver(serviceSchema),
    defaultValues: {
      categoria: 'guia',
      unidad_precio: 'por persona',
      fuente: 'Prestador local verificado',
      publicado: true,
      consentimiento_contacto_publico: false,
    },
  });

  const currentImageUrl = watch('imagen_url');

  const saveMutation = useMutation({
    mutationFn: async (values: ServiceFormValues) => {
      const payload = {
        ...values,
        destino_id: values.destino_id ? values.destino_id : null,
        horario_referencial: values.horario_referencial || null,
        disponibilidad_referencial: values.disponibilidad_referencial || null,
        imagen_url: values.imagen_url || null,
      };
      if (editingService) {
        return servicesApi.update(editingService.id, payload);
      }
      return servicesApi.create(payload);
    },
    onSuccess: () => {
      setFeedback(
        editingService
          ? 'Servicio actualizado correctamente.'
          : 'Servicio publicado en el catálogo.',
      );
      setErrorMsg(null);
      setEditingService(null);
      reset({
        categoria: 'guia',
        unidad_precio: 'por persona',
        fuente: 'Prestador local verificado',
        publicado: true,
        consentimiento_contacto_publico: false,
      });
      void queryClient.invalidateQueries({ queryKey: ['services', 'mine'] });
    },
    onError: (err) => {
      setErrorMsg(err instanceof ApiClientError ? err.message : 'No se pudo guardar el servicio.');
    },
  });

  const handleEdit = (srv: ServiceItem) => {
    setEditingService(srv);
    setFeedback(null);
    setErrorMsg(null);
    reset({
      nombre: srv.nombre,
      categoria: srv.categoria,
      distrito: srv.distrito,
      destino_id: srv.destino_id ?? '',
      descripcion: srv.descripcion,
      precio_referencial: srv.precio_referencial !== null ? Number(srv.precio_referencial) : 0,
      unidad_precio: srv.unidad_precio,
      horario_referencial: srv.horario_referencial ?? '',
      disponibilidad_referencial: srv.disponibilidad_referencial ?? '',
      fuente: srv.fuente,
      imagen_url: srv.imagen_url ?? '',
      publicado: srv.publicado,
      consentimiento_contacto_publico: srv.consentimiento_contacto_publico,
    });
  };

  const handleImageUpload = async (file: File | undefined) => {
    if (!file) return;
    setUploadingImage(true);
    setErrorMsg(null);
    try {
      const res = await servicesApi.uploadImage(file);
      setValue('imagen_url', res.imagen_url);
      setFeedback('Imagen subida correctamente a /uploads.');
    } catch (err) {
      setErrorMsg(err instanceof ApiClientError ? err.message : 'Error al subir la imagen.');
    } finally {
      setUploadingImage(false);
    }
  };

  return (
    <main className="mx-auto max-w-6xl px-4 py-10 sm:px-6 lg:px-8">
      <div className="mb-8 flex items-center gap-3">
        <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-terracota-600 text-white">
          <Store className="h-6 w-6" aria-hidden="true" />
        </div>
        <div>
          <h1 className="text-3xl font-extrabold text-piedra-900">Panel del Prestador</h1>
          <p className="text-sm text-piedra-800/80">
            Gestiona tus servicios con tarifas referenciales y control explícito de consentimiento.
          </p>
        </div>
      </div>

      <div className="grid gap-8 lg:grid-cols-12">
        <Card className="h-fit p-6 lg:col-span-5">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="inline-flex items-center gap-2 text-lg font-extrabold text-piedra-900">
              <PlusCircle className="h-5 w-5 text-ampay-700" aria-hidden="true" />
              {editingService ? 'Editar servicio' : 'Publicar nuevo servicio'}
            </h2>
            {editingService ? (
              <Button
                variant="ghost"
                size="sm"
                onClick={() => {
                  setEditingService(null);
                  reset();
                }}
              >
                Cancelar edición
              </Button>
            ) : null}
          </div>

          {feedback ? (
            <Alert tone="success" className="mb-4">
              {feedback}
            </Alert>
          ) : null}
          {errorMsg ? (
            <Alert tone="error" className="mb-4">
              {errorMsg}
            </Alert>
          ) : null}

          <form onSubmit={handleSubmit((v) => saveMutation.mutate(v))} className="space-y-3.5">
            <div>
              <label htmlFor="srv-name" className="mb-1 block text-xs font-semibold text-piedra-900">
                Nombre del servicio *
              </label>
              <input
                id="srv-name"
                type="text"
                className="w-full rounded-xl border border-piedra-200 px-3 py-2 text-sm"
                {...register('nombre')}
              />
              {errors.nombre ? (
                <p className="mt-1 text-xs text-red-700">{errors.nombre.message}</p>
              ) : null}
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label htmlFor="srv-cat" className="mb-1 block text-xs font-semibold text-piedra-900">
                  Categoría *
                </label>
                <select
                  id="srv-cat"
                  className="w-full rounded-xl border border-piedra-200 bg-white px-3 py-2 text-sm"
                  {...register('categoria')}
                >
                  <option value="guia">Guía</option>
                  <option value="hospedaje">Hospedaje</option>
                  <option value="restaurante">Restaurante</option>
                  <option value="experiencia">Experiencia</option>
                  <option value="transporte">Transporte</option>
                </select>
              </div>

              <div>
                <label
                  htmlFor="srv-distrito"
                  className="mb-1 block text-xs font-semibold text-piedra-900"
                >
                  Distrito *
                </label>
                <input
                  id="srv-distrito"
                  type="text"
                  placeholder="Abancay"
                  className="w-full rounded-xl border border-piedra-200 px-3 py-2 text-sm"
                  {...register('distrito')}
                />
                {errors.distrito ? (
                  <p className="mt-1 text-xs text-red-700">{errors.distrito.message}</p>
                ) : null}
              </div>
            </div>

            <div>
              <label htmlFor="srv-dest" className="mb-1 block text-xs font-semibold text-piedra-900">
                Destino asociado (opcional)
              </label>
              <select
                id="srv-dest"
                className="w-full rounded-xl border border-piedra-200 bg-white px-3 py-2 text-sm"
                {...register('destino_id')}
              >
                <option value="">Sin destino específico</option>
                {destinationsQuery.data?.items.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.nombre} ({d.distrito})
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="srv-desc" className="mb-1 block text-xs font-semibold text-piedra-900">
                Descripción *
              </label>
              <textarea
                id="srv-desc"
                rows={3}
                className="w-full rounded-xl border border-piedra-200 px-3 py-2 text-sm"
                {...register('descripcion')}
              />
              {errors.descripcion ? (
                <p className="mt-1 text-xs text-red-700">{errors.descripcion.message}</p>
              ) : null}
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label
                  htmlFor="srv-price"
                  className="mb-1 block text-xs font-semibold text-piedra-900"
                >
                  Precio referencial (S/) *
                </label>
                <input
                  id="srv-price"
                  type="number"
                  step="0.5"
                  className="w-full rounded-xl border border-piedra-200 px-3 py-2 text-sm"
                  {...register('precio_referencial')}
                />
                {errors.precio_referencial ? (
                  <p className="mt-1 text-xs text-red-700">{errors.precio_referencial.message}</p>
                ) : null}
              </div>

              <div>
                <label
                  htmlFor="srv-unit"
                  className="mb-1 block text-xs font-semibold text-piedra-900"
                >
                  Unidad *
                </label>
                <input
                  id="srv-unit"
                  type="text"
                  className="w-full rounded-xl border border-piedra-200 px-3 py-2 text-sm"
                  {...register('unidad_precio')}
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label
                  htmlFor="srv-sched"
                  className="mb-1 block text-xs font-semibold text-piedra-900"
                >
                  Horario referencial
                </label>
                <input
                  id="srv-sched"
                  type="text"
                  placeholder="08:00 - 16:00"
                  className="w-full rounded-xl border border-piedra-200 px-3 py-2 text-sm"
                  {...register('horario_referencial')}
                />
              </div>
              <div>
                <label
                  htmlFor="srv-avail"
                  className="mb-1 block text-xs font-semibold text-piedra-900"
                >
                  Disponibilidad
                </label>
                <input
                  id="srv-avail"
                  type="text"
                  placeholder="Previa coordinación"
                  className="w-full rounded-xl border border-piedra-200 px-3 py-2 text-sm"
                  {...register('disponibilidad_referencial')}
                />
              </div>
            </div>

            <div>
              <label htmlFor="srv-fuente" className="mb-1 block text-xs font-semibold text-piedra-900">
                Fuente del dato *
              </label>
              <input
                id="srv-fuente"
                type="text"
                className="w-full rounded-xl border border-piedra-200 px-3 py-2 text-sm"
                {...register('fuente')}
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold text-piedra-900">
                Imagen del servicio (opcional)
              </label>
              <label className="inline-flex cursor-pointer items-center gap-2 rounded-xl border border-piedra-200 bg-piedra-50 px-3 py-2 text-xs font-semibold text-piedra-900 hover:bg-piedra-100">
                <Upload className="h-4 w-4 text-ampay-700" aria-hidden="true" />
                {uploadingImage ? 'Subiendo...' : 'Subir imagen JPG/PNG/WebP'}
                <input
                  type="file"
                  accept=".jpg,.jpeg,.png,.webp"
                  className="sr-only"
                  onChange={(e) => void handleImageUpload(e.target.files?.[0])}
                />
              </label>
              {currentImageUrl ? (
                <p className="mt-1 text-[11px] text-ampay-700">Archivo: {currentImageUrl}</p>
              ) : null}
            </div>

            <div className="space-y-2 rounded-xl border border-piedra-200 bg-piedra-50 p-3">
              <label className="flex items-start gap-2 text-xs text-piedra-900">
                <input
                  type="checkbox"
                  className="mt-0.5 h-4 w-4 rounded"
                  {...register('consentimiento_contacto_publico')}
                />
                <span>
                  Autorizo publicar mi teléfono y correo comercial en la ficha pública de este
                  servicio.
                </span>
              </label>
              <label className="flex items-center gap-2 text-xs text-piedra-900">
                <input type="checkbox" className="h-4 w-4 rounded" {...register('publicado')} />
                <span>Publicar inmediatamente en el catálogo</span>
              </label>
            </div>

            <Button type="submit" className="w-full" isLoading={isSubmitting || saveMutation.isPending}>
              {editingService ? 'Guardar cambios' : 'Publicar servicio'}
            </Button>
          </form>
        </Card>

        <section className="space-y-4 lg:col-span-7" aria-label="Mis servicios publicados">
          <h2 className="text-xl font-bold text-piedra-900">
            Mis servicios ({myServicesQuery.data?.total ?? 0})
          </h2>

          {myServicesQuery.isLoading ? <Skeleton className="h-48 w-full" /> : null}

          {myServicesQuery.data && myServicesQuery.data.items.length === 0 ? (
            <EmptyState
              title="Aún no has publicado servicios"
              description="Completa el formulario de la izquierda para ofrecer tu servicio en Apurímac."
            />
          ) : null}

          {myServicesQuery.data?.items.map((srv) => (
            <Card key={srv.id} className="p-5">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <div className="mb-2 flex flex-wrap gap-1.5">
                    <Badge variant="terracota" className="capitalize">
                      {srv.categoria}
                    </Badge>
                    <ReferentialPriceBadge />
                    {srv.es_dato_de_prueba ? <TestDataBadge /> : null}
                    <Badge variant={srv.publicado ? 'ampay' : 'neutral'}>
                      {srv.publicado ? 'Publicado' : 'Oculto'}
                    </Badge>
                  </div>
                  <h3 className="text-lg font-bold text-piedra-900">{srv.nombre}</h3>
                  <p className="text-xs text-piedra-800/80">
                    {srv.distrito} · S/ {Number(srv.precio_referencial ?? 0).toFixed(0)}{' '}
                    {srv.unidad_precio}
                  </p>
                </div>

                <Button variant="outline" size="sm" onClick={() => handleEdit(srv)}>
                  <Edit3 className="h-4 w-4" aria-hidden="true" />
                  Editar
                </Button>
              </div>
              <p className="mt-2 text-sm text-piedra-800">{srv.descripcion}</p>
            </Card>
          ))}
        </section>
      </div>
    </main>
  );
}
