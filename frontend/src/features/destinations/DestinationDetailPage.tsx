import { useMutation, useQuery } from '@tanstack/react-query';
import {
  ArrowLeft,
  CalendarClock,
  CheckCircle2,
  ExternalLink,
  Flag,
  Heart,
  MapPin,
  Navigation,
  Store,
} from 'lucide-react';
import { useState, type FormEvent } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { Alert } from '../../components/ui/Alert';
import { Badge } from '../../components/ui/Badge';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { Skeleton } from '../../components/ui/Skeleton';
import {
  EstimateBadge,
  ReferentialPriceBadge,
  TestDataBadge,
} from '../../components/ui/TrustBadges';
import { ApiClientError, resolveMediaUrl } from '../../lib/api/client';
import { destinationsApi } from '../../lib/api/destinations';
import { favoritesApi } from '../../lib/api/favorites';
import { servicesApi } from '../../lib/api/services';
import { useAuth } from '../auth/auth-context';
import { ReviewSection } from '../services/ReviewSection';

export function DestinationDetailPage() {
  const { id = '' } = useParams<{ id: string }>();
  const { user } = useAuth();
  const navigate = useNavigate();

  const [favMsg, setFavMsg] = useState<string | null>(null);
  const [reportMotivo, setReportMotivo] = useState('');
  const [reportOpen, setReportOpen] = useState(false);
  const [reportMsg, setReportMsg] = useState<string | null>(null);

  const detailQuery = useQuery({
    queryKey: ['destination', id],
    queryFn: () => destinationsApi.getById(id),
    enabled: Boolean(id),
  });

  const relatedServicesQuery = useQuery({
    queryKey: ['services', 'by-destination', id],
    queryFn: () => servicesApi.list({ destino_id: id, page_size: 12 }),
    enabled: Boolean(id),
  });

  const favoriteMutation = useMutation({
    mutationFn: () => favoritesApi.add({ tipo_item: 'destino', destino_id: id }),
    onSuccess: () => setFavMsg('Destino guardado en tus favoritos.'),
    onError: (err) => {
      setFavMsg(
        err instanceof ApiClientError ? err.message : 'No se pudo guardar en favoritos.',
      );
    },
  });

  const reportMutation = useMutation({
    mutationFn: () => destinationsApi.report(id, { motivo: reportMotivo }),
    onSuccess: (res) => {
      setReportMsg(res.message);
      setReportMotivo('');
      setReportOpen(false);
    },
  });

  const handleSaveFavorite = () => {
    if (!user) {
      navigate('/login');
      return;
    }
    favoriteMutation.mutate();
  };

  const handleReportSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (!user) {
      navigate('/login');
      return;
    }
    if (reportMotivo.trim().length < 5) return;
    reportMutation.mutate();
  };

  if (detailQuery.isLoading) {
    return (
      <main className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
        <Skeleton className="mb-6 h-8 w-40" />
        <Skeleton className="mb-6 h-80 w-full" />
        <Skeleton className="h-40 w-full" />
      </main>
    );
  }

  if (detailQuery.isError || !detailQuery.data) {
    return (
      <main className="mx-auto max-w-3xl px-4 py-12">
        <Alert tone="error" title="Destino no encontrado">
          No pudimos encontrar este destino en el catálogo de Apurímac.
        </Alert>
        <div className="mt-4">
          <Link to="/explorar">
            <Button variant="outline">Volver al explorador</Button>
          </Link>
        </div>
      </main>
    );
  }

  const dest = detailQuery.data;
  const minP = dest.precio_referencial_min;
  const maxP = dest.precio_referencial_max;
  const priceText =
    minP !== null && maxP !== null
      ? `S/ ${Number(minP).toFixed(0)} - S/ ${Number(maxP).toFixed(0)}`
      : 'Por confirmar en sede';

  const lat = dest.latitud !== null ? Number(dest.latitud) : null;
  const lng = dest.longitud !== null ? Number(dest.longitud) : null;
  const hasCoords = lat !== null && lng !== null && Number.isFinite(lat) && Number.isFinite(lng);

  return (
    <main className="mx-auto max-w-5xl px-4 py-8 sm:px-6 lg:px-8">
      <Link
        to="/explorar"
        className="mb-5 inline-flex items-center gap-1.5 text-sm font-semibold text-ampay-700 hover:underline"
      >
        <ArrowLeft className="h-4 w-4" aria-hidden="true" />
        Volver al explorador
      </Link>

      <div className="overflow-hidden rounded-3xl border border-piedra-200 bg-white shadow-sm">
        <img
          src={resolveMediaUrl(dest.imagen_url)}
          alt={`${dest.nombre} en ${dest.distrito}`}
          className="h-64 w-full object-cover sm:h-80"
        />

        <div className="p-6 sm:p-8">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div className="flex flex-wrap items-center gap-2">
              <Badge variant="ampay" className="capitalize">
                {dest.categoria}
              </Badge>
              <ReferentialPriceBadge />
              {dest.es_dato_de_prueba ? <TestDataBadge /> : null}
              {dest.traslado_es_estimacion ? <EstimateBadge /> : null}
            </div>

            <div className="flex flex-wrap gap-2">
              <Button
                variant="outline"
                size="sm"
                onClick={handleSaveFavorite}
                isLoading={favoriteMutation.isPending}
              >
                <Heart className="h-4 w-4 text-terracota-600" aria-hidden="true" />
                Guardar favorito
              </Button>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setReportOpen((prev) => !prev)}
              >
                <Flag className="h-4 w-4" aria-hidden="true" />
                Reportar dato
              </Button>
            </div>
          </div>

          <h1 className="mt-4 text-3xl font-extrabold text-piedra-900">{dest.nombre}</h1>
          <p className="mt-1 inline-flex items-center gap-1.5 text-sm font-medium text-piedra-800/80">
            <MapPin className="h-4 w-4 text-terracota-600" aria-hidden="true" />
            {dest.distrito}, Provincia de {dest.provincia}, Apurímac
          </p>

          {favMsg ? (
            <Alert tone="info" className="mt-4">
              {favMsg}
            </Alert>
          ) : null}

          {reportMsg ? (
            <Alert tone="success" className="mt-4">
              {reportMsg}
            </Alert>
          ) : null}

          {reportOpen ? (
            <form
              onSubmit={handleReportSubmit}
              className="mt-4 flex flex-col gap-2 rounded-2xl border border-piedra-200 bg-piedra-50 p-4 sm:flex-row"
            >
              <input
                type="text"
                value={reportMotivo}
                onChange={(e) => setReportMotivo(e.target.value)}
                placeholder="Ej. El horario de atención o tarifa cambió..."
                className="flex-1 rounded-xl border border-piedra-200 bg-white px-3 py-2 text-sm"
              />
              <Button type="submit" size="sm" isLoading={reportMutation.isPending}>
                Enviar reporte
              </Button>
            </form>
          ) : null}

          <p className="mt-5 leading-relaxed text-piedra-800">{dest.descripcion}</p>

          <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-2xl bg-piedra-50 p-4">
              <p className="text-xs font-bold uppercase text-piedra-800/70">Costo referencial</p>
              <p className="mt-1 text-base font-bold text-piedra-900">{priceText}</p>
            </div>
            <div className="rounded-2xl bg-piedra-50 p-4">
              <p className="text-xs font-bold uppercase text-piedra-800/70">Duración sugerida</p>
              <p className="mt-1 text-base font-bold text-piedra-900">
                {dest.duracion_sugerida_horas} horas aprox.
              </p>
            </div>
            <div className="rounded-2xl bg-piedra-50 p-4">
              <p className="text-xs font-bold uppercase text-piedra-800/70">Horario referencial</p>
              <p className="mt-1 text-sm font-semibold text-piedra-900">
                {dest.horario_referencial ?? 'No registrado — confirmar antes de ir'}
              </p>
            </div>
            <div className="rounded-2xl bg-piedra-50 p-4">
              <p className="text-xs font-bold uppercase text-piedra-800/70">
                Traslado desde Abancay
              </p>
              <p className="mt-1 text-sm font-semibold text-piedra-900">
                {dest.tiempo_traslado_desde_abancay ?? 'Por confirmar'} (estimación)
              </p>
            </div>
          </div>

          {dest.recomendaciones_practicas.length > 0 ? (
            <div className="mt-6">
              <h2 className="text-lg font-bold text-piedra-900">Recomendaciones prácticas</h2>
              <ul className="mt-2 space-y-1.5">
                {dest.recomendaciones_practicas.map((tip) => (
                  <li key={tip} className="flex items-start gap-2 text-sm text-piedra-800">
                    <CheckCircle2
                      className="mt-0.5 h-4 w-4 shrink-0 text-ampay-700"
                      aria-hidden="true"
                    />
                    <span>{tip}</span>
                  </li>
                ))}
              </ul>
            </div>
          ) : null}

          {hasCoords ? (
            <div className="mt-6">
              <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h2 className="inline-flex items-center gap-1.5 text-lg font-bold text-piedra-900">
                    <Navigation className="h-4 w-4 text-ampay-700" aria-hidden="true" />
                    Ubicación en Apurímac
                  </h2>
                  <p className="text-xs text-piedra-800/75">
                    Coordenadas: {lat.toFixed(4)}, {lng.toFixed(4)}
                  </p>
                </div>
                <a
                  href={`https://www.google.com/maps/search/?api=1&query=${lat},${lng}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 rounded-xl border border-ampay-700 px-3.5 py-2 text-xs font-semibold text-ampay-700 transition-colors hover:bg-ampay-50"
                >
                  Abrir en Google Maps
                  <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
                </a>
              </div>
              <iframe
                src={`https://www.openstreetmap.org/export/embed.html?bbox=${(lng - 0.04).toFixed(5)},${(lat - 0.03).toFixed(5)},${(lng + 0.04).toFixed(5)},${(lat + 0.03).toFixed(5)}&layer=mapnik&marker=${lat.toFixed(5)},${lng.toFixed(5)}`}
                title={`Mapa de ubicación de ${dest.nombre}`}
                loading="lazy"
                className="h-64 w-full rounded-2xl border border-piedra-200"
              />
            </div>
          ) : null}

          <Alert tone="warning" title="Transparencia y trazabilidad" className="mt-6">
            <p className="mb-1 text-xs font-semibold">Fuente: {dest.fuente}</p>
            <ul className="list-disc space-y-0.5 pl-4 text-xs">
              {dest.advertencias_transparencia.map((adv) => (
                <li key={adv}>{adv}</li>
              ))}
            </ul>
          </Alert>
        </div>
      </div>

      <section className="mt-10" aria-label="Servicios locales relacionados">
        <div className="mb-4 flex items-center gap-2">
          <Store className="h-5 w-5 text-terracota-600" aria-hidden="true" />
          <h2 className="text-2xl font-extrabold text-piedra-900">
            Servicios locales relacionados
          </h2>
        </div>

        {relatedServicesQuery.isLoading ? <Skeleton className="h-44 w-full" /> : null}

        {relatedServicesQuery.data && relatedServicesQuery.data.items.length === 0 ? (
          <Alert tone="info">
            Aún no hay servicios locales vinculados directamente a este destino.
          </Alert>
        ) : null}

        {relatedServicesQuery.data && relatedServicesQuery.data.items.length > 0 ? (
          <div className="grid gap-6 md:grid-cols-2">
            {relatedServicesQuery.data.items.map((srv) => (
              <Card key={srv.id} className="p-5">
                <div className="flex flex-wrap items-center gap-1.5">
                  <Badge variant="terracota" className="capitalize">
                    {srv.categoria}
                  </Badge>
                  <ReferentialPriceBadge />
                  {srv.es_dato_de_prueba ? <TestDataBadge /> : null}
                </div>
                <h3 className="mt-2.5 text-lg font-bold text-piedra-900">{srv.nombre}</h3>
                <p className="text-xs font-semibold text-ampay-700">
                  Prestador: {srv.prestador.nombre_comercial} · {srv.distrito}
                </p>
                <p className="mt-2 text-sm text-piedra-800">{srv.descripcion}</p>

                <div className="mt-3 space-y-1 rounded-xl bg-piedra-50 p-3 text-xs text-piedra-800">
                  <p className="font-bold text-piedra-900">
                    Tarifa referencial:{' '}
                    {srv.precio_referencial !== null
                      ? `S/ ${Number(srv.precio_referencial).toFixed(0)} ${srv.unidad_precio}`
                      : 'Consultar con prestador'}
                  </p>
                  <p className="inline-flex items-center gap-1">
                    <CalendarClock className="h-3.5 w-3.5 text-ampay-700" aria-hidden="true" />
                    {srv.horario_referencial ?? 'Horario a coordinar con el prestador'}
                  </p>
                  {srv.prestador.telefono_contacto ? (
                    <p>Contacto autorizado: {srv.prestador.telefono_contacto}</p>
                  ) : (
                    <p className="text-piedra-800/70">
                      Contacto protegido hasta confirmación directa.
                    </p>
                  )}
                </div>

                <ReviewSection serviceId={srv.id} />
              </Card>
            ))}
          </div>
        ) : null}
      </section>
    </main>
  );
}
