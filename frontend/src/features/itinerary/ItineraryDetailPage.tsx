import { useQuery } from '@tanstack/react-query';
import { ArrowLeft, Check, Clock, Copy, Printer, Share2, Wallet } from 'lucide-react';
import { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { Alert } from '../../components/ui/Alert';
import { Badge } from '../../components/ui/Badge';
import { Button } from '../../components/ui/Button';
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
  const [copied, setCopied] = useState(false);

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
  const pricedActivities = it.detalles.filter((d) => {
    if (d.costo_referencial_estimado === null) return false;
    return Number.isFinite(Number(d.costo_referencial_estimado));
  });
  const pricedCount = pricedActivities.length;
  const estimatedTotal = pricedActivities.reduce(
    (sum, d) => sum + Number(d.costo_referencial_estimado),
    0,
  );

  const buildWhatsAppSummary = (): string => {
    const lines: string[] = [
      `*${it.titulo}*`,
      `Duración: ${it.dias} día(s) · Presupuesto: ${it.presupuesto}`,
    ];
    if (it.zona_preferida) {
      lines.push(`Zona: ${it.zona_preferida}`);
    }
    for (const dayNum of days) {
      lines.push('', `*Día ${dayNum}*`);
      const dayItems = it.detalles.filter((d) => d.dia === dayNum);
      for (const act of dayItems) {
        const blockLabel = act.bloque_horario === 'manana' ? 'Mañana' : act.bloque_horario;
        const costText =
          act.costo_referencial_estimado !== null &&
          Number.isFinite(Number(act.costo_referencial_estimado))
            ? ` (S/ ${Number(act.costo_referencial_estimado).toFixed(0)} ref.)`
            : '';
        lines.push(`• [${blockLabel}] ${act.titulo_actividad}${costText}`);
      }
    }
    if (pricedCount > 0) {
      lines.push('', `Total estimado referencial: S/ ${estimatedTotal.toFixed(0)}`);
    }
    lines.push('', 'Tarifas referenciales · generadas en RUTAS VIVAS AI');
    return lines.join('\n');
  };

  const handleCopySummary = async () => {
    try {
      await navigator.clipboard.writeText(buildWhatsAppSummary());
      setCopied(true);
      window.setTimeout(() => setCopied(false), 2500);
    } catch {
      setCopied(false);
    }
  };

  const whatsappHref = `https://wa.me/?text=${encodeURIComponent(buildWhatsAppSummary())}`;

  return (
    <main className="mx-auto max-w-4xl px-4 py-10 sm:px-6">
      <Link
        to="/favoritos"
        className="mb-5 inline-flex items-center gap-1.5 text-sm font-semibold text-ampay-700 hover:underline print:hidden"
      >
        <ArrowLeft className="h-4 w-4" aria-hidden="true" />
        Volver a Guardados
      </Link>

      <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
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

        <div className="flex flex-wrap gap-2 print:hidden">
          <Button variant="outline" size="sm" onClick={() => void handleCopySummary()}>
            {copied ? (
              <>
                <Check className="h-4 w-4 text-ampay-700" aria-hidden="true" />
                ¡Copiado!
              </>
            ) : (
              <>
                <Copy className="h-4 w-4" aria-hidden="true" />
                Copiar para WhatsApp
              </>
            )}
          </Button>
          <a
            href={whatsappHref}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 rounded-xl bg-ampay-700 px-3.5 py-2 text-xs font-semibold text-white transition-colors hover:bg-ampay-800"
          >
            <Share2 className="h-4 w-4" aria-hidden="true" />
            Compartir en WhatsApp
          </a>
          <Button variant="outline" size="sm" onClick={() => window.print()}>
            <Printer className="h-4 w-4" aria-hidden="true" />
            Imprimir / PDF
          </Button>
        </div>
      </div>

      <div className="mb-6 grid gap-3 sm:grid-cols-3">
        <Card className="p-4">
          <p className="text-xs font-bold uppercase text-piedra-800/70">Duración</p>
          <p className="mt-1 text-xl font-extrabold text-piedra-900">{it.dias} día(s)</p>
          {it.zona_preferida ? (
            <p className="mt-1 text-xs text-piedra-800/80">Zona: {it.zona_preferida}</p>
          ) : null}
        </Card>
        <Card className="p-4">
          <p className="text-xs font-bold uppercase text-piedra-800/70">
            Actividades planificadas
          </p>
          <p className="mt-1 text-xl font-extrabold text-piedra-900">{it.detalles.length}</p>
          {it.intereses.length > 0 ? (
            <div className="mt-1.5 flex flex-wrap gap-1">
              {it.intereses.map((interes) => (
                <Badge key={interes} variant="neutral" className="capitalize">
                  {interes}
                </Badge>
              ))}
            </div>
          ) : null}
        </Card>
        <Card className="p-4">
          <p className="inline-flex items-center gap-1 text-xs font-bold uppercase text-piedra-800/70">
            <Wallet className="h-3.5 w-3.5 text-terracota-600" aria-hidden="true" />
            Costo total referencial
          </p>
          <p className="mt-1 text-xl font-extrabold text-ampay-700">
            S/ {estimatedTotal.toFixed(0)}
          </p>
          <p className="mt-1 text-xs text-piedra-800/75">
            Basado en {pricedCount} actividad(es) · confirmar con prestadores
          </p>
        </Card>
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
