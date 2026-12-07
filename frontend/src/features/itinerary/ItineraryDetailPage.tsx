import { useQuery } from '@tanstack/react-query';
import { ArrowLeft, Clock } from 'lucide-react';
import { Link, useParams } from 'react-router-dom';
import { Alert } from '../../components/ui/Alert';
import { Badge } from '../../components/ui/Badge';
import { Card } from '../../components/ui/Card';
import { Skeleton } from '../../components/ui/Skeleton';
import {
  EstimateBadge,
  GeneratedByAIBadge,
  ReferentialPriceBadge,
} from '../../components/ui/TrustBadges';
import { itinerariesApi } from '../../lib/api/itineraries';

export function ItineraryDetailPage() {
  const { id = '' } = useParams<{ id: string }>();

  const query = useQuery({
    queryKey: ['itinerary', id],
    queryFn: () => itinerariesApi.getById(id),
    enabled: Boolean(id),
  });

  if (query.isLoading) {
    return (
      <main className="mx-auto max-w-4xl px-4 py-10">
        <Skeleton className="mb-4 h-10 w-64" />
        <Skeleton className="h-64 w-full" />
      </main>
    );
  }

  if (query.isError || !query.data) {
    return (
      <main className="mx-auto max-w-3xl px-4 py-12">
        <Alert tone="error" title="No pudimos abrir el itinerario">
          Verifica que el itinerario exista y pertenezca a tu cuenta.
        </Alert>
      </main>
    );
  }

  const it = query.data;
  const days = Array.from(new Set(it.detalles.map((d) => d.dia))).sort((a, b) => a - b);

  return (
    <main className="mx-auto max-w-4xl px-4 py-10 sm:px-6">
      <Link
        to="/favoritos"
        className="mb-5 inline-flex items-center gap-1.5 text-sm font-semibold text-ampay-700 hover:underline"
      >
        <ArrowLeft className="h-4 w-4" aria-hidden="true" />
        Volver a Guardados
      </Link>

      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="mb-2 flex flex-wrap gap-2">
            <Badge variant="ampay">{it.dias} días</Badge>
            <Badge variant="neutral" className="capitalize">
              Presupuesto {it.presupuesto}
            </Badge>
            {it.generado_por_ia ? <GeneratedByAIBadge /> : null}
          </div>
          <h1 className="text-3xl font-extrabold text-piedra-900">{it.titulo}</h1>
        </div>
      </div>

      <div className="space-y-6">
        {days.map((dayNum) => (
          <Card key={dayNum} className="p-6">
            <h2 className="mb-4 text-lg font-extrabold text-piedra-900">Día {dayNum}</h2>
            <div className="space-y-3">
              {it.detalles
                .filter((d) => d.dia === dayNum)
                .map((act) => (
                  <div key={act.id} className="rounded-xl border border-piedra-200 bg-piedra-50 p-4">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex flex-wrap gap-1.5">
                        <Badge variant="neutral" className="uppercase">
                          {act.bloque_horario === 'manana' ? 'Mañana' : act.bloque_horario}
                        </Badge>
                        <ReferentialPriceBadge />
                        {act.traslado_es_estimacion ? <EstimateBadge /> : null}
                      </div>
                      {act.destino_id ? (
                        <Link
                          to={`/destinos/${act.destino_id}`}
                          className="text-xs font-bold text-ampay-700 hover:underline"
                        >
                          Ver ficha del destino →
                        </Link>
                      ) : null}
                    </div>
                    <h3 className="mt-2 text-base font-bold text-piedra-900">
                      {act.titulo_actividad}
                    </h3>
                    <p className="mt-1 text-xs text-piedra-800">{act.motivo_recomendacion}</p>
                    <div className="mt-2 flex flex-wrap gap-4 text-xs text-piedra-800">
                      {act.tiempo_traslado_texto ? (
                        <span className="inline-flex items-center gap-1">
                          <Clock className="h-3.5 w-3.5 text-terracota-600" aria-hidden="true" />
                          {act.tiempo_traslado_texto}
                        </span>
                      ) : null}
                      {act.costo_referencial_estimado !== null ? (
                        <span>
                          Costo ref.: S/ {Number(act.costo_referencial_estimado).toFixed(0)}
                        </span>
                      ) : null}
                    </div>
                  </div>
                ))}
            </div>
          </Card>
        ))}

        {it.advertencias.length > 0 ? (
          <Alert tone="warning" title="Notas importantes">
            <ul className="list-disc space-y-1 pl-4 text-xs">
              {it.advertencias.map((w) => (
                <li key={w}>{w}</li>
              ))}
            </ul>
          </Alert>
        ) : null}
      </div>
    </main>
  );
}
