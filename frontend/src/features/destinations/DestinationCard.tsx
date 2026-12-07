import { Clock, MapPin } from 'lucide-react';
import { Link } from 'react-router-dom';
import { Badge } from '../../components/ui/Badge';
import { Card } from '../../components/ui/Card';
import { ReferentialPriceBadge, TestDataBadge } from '../../components/ui/TrustBadges';
import { resolveMediaUrl } from '../../lib/api/client';
import type { DestinationListItem } from '../../types/catalog';

interface DestinationCardProps {
  destination: DestinationListItem;
}

export function DestinationCard({ destination }: DestinationCardProps) {
  const minP = destination.precio_referencial_min;
  const maxP = destination.precio_referencial_max;
  const priceText =
    minP !== null && maxP !== null
      ? `S/ ${Number(minP).toFixed(0)} - S/ ${Number(maxP).toFixed(0)}`
      : 'Por confirmar';

  return (
    <Card className="flex flex-col overflow-hidden">
      <Link to={`/destinos/${destination.id}`} className="group block overflow-hidden">
        <img
          src={resolveMediaUrl(destination.imagen_url)}
          alt={`${destination.nombre} en ${destination.distrito}, Apurímac`}
          loading="lazy"
          className="h-48 w-full object-cover transition-transform duration-300 group-hover:scale-105"
        />
      </Link>

      <div className="flex flex-1 flex-col p-5">
        <div className="mb-2.5 flex flex-wrap items-center gap-1.5">
          <Badge variant="ampay" className="capitalize">
            {destination.categoria}
          </Badge>
          <ReferentialPriceBadge />
          {destination.es_dato_de_prueba ? <TestDataBadge /> : null}
        </div>

        <Link
          to={`/destinos/${destination.id}`}
          className="text-lg font-bold text-piedra-900 hover:text-ampay-700"
        >
          {destination.nombre}
        </Link>

        <p className="mt-1.5 line-clamp-2 flex-1 text-sm text-piedra-800/85">
          {destination.descripcion_corta}
        </p>

        <div className="mt-4 space-y-1.5 border-t border-piedra-200 pt-3 text-xs text-piedra-800">
          <div className="flex items-center justify-between">
            <span className="inline-flex items-center gap-1">
              <MapPin className="h-3.5 w-3.5 text-terracota-600" aria-hidden="true" />
              {destination.distrito}, {destination.provincia}
            </span>
            <span className="inline-flex items-center gap-1">
              <Clock className="h-3.5 w-3.5 text-ampay-700" aria-hidden="true" />
              {destination.duracion_sugerida_horas} h
            </span>
          </div>
          <div className="flex items-center justify-between font-semibold text-piedra-900">
            <span>Tarifa referencial: {priceText}</span>
            <span className="capitalize text-ampay-700">Presupuesto {destination.nivel_presupuesto}</span>
          </div>
        </div>
      </div>
    </Card>
  );
}
