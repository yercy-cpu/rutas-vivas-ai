import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { CalendarDays, Heart, Trash2 } from 'lucide-react';
import { Link } from 'react-router-dom';
import { Alert } from '../../components/ui/Alert';
import { Badge } from '../../components/ui/Badge';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { EmptyState } from '../../components/ui/EmptyState';
import { Skeleton } from '../../components/ui/Skeleton';
import { GeneratedByAIBadge, TestDataBadge } from '../../components/ui/TrustBadges';
import { resolveMediaUrl } from '../../lib/api/client';
import { favoritesApi } from '../../lib/api/favorites';
import { itinerariesApi } from '../../lib/api/itineraries';

export function FavoritesPage() {
  const queryClient = useQueryClient();

  const favoritesQuery = useQuery({
    queryKey: ['favorites'],
    queryFn: () => favoritesApi.list(),
  });

  const itinerariesQuery = useQuery({
    queryKey: ['itineraries'],
    queryFn: () => itinerariesApi.list(),
  });

  const deleteFavoriteMutation = useMutation({
    mutationFn: (id: string) => favoritesApi.remove(id),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['favorites'] });
    },
  });

  return (
    <main className="mx-auto max-w-6xl px-4 py-10 sm:px-6 lg:px-8">
      <h1 className="text-3xl font-extrabold text-piedra-900">Favoritos e Itinerarios Guardados</h1>
      <p className="mt-1 text-sm text-piedra-800/80">
        Accede rápidamente a tus lugares preferidos de Apurímac y a tus rutas planificadas.
      </p>

      <section className="mt-8" aria-label="Mis itinerarios guardados">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="inline-flex items-center gap-2 text-xl font-bold text-piedra-900">
            <CalendarDays className="h-5 w-5 text-ampay-700" aria-hidden="true" />
            Mis itinerarios ({itinerariesQuery.data?.total ?? 0})
          </h2>
          <Link to="/planificador">
            <Button variant="outline" size="sm">
              Crear nuevo itinerario
            </Button>
          </Link>
        </div>

        {itinerariesQuery.isLoading ? <Skeleton className="h-32 w-full" /> : null}
        {itinerariesQuery.isError ? (
          <Alert tone="error">No pudimos cargar tus itinerarios.</Alert>
        ) : null}

        {itinerariesQuery.data && itinerariesQuery.data.items.length === 0 ? (
          <EmptyState
            title="Aún no tienes itinerarios guardados"
            description="Usa el planificador o conversa con RUTAS AI para armar y guardar tu primer viaje."
            action={
              <Link to="/asistente">
                <Button size="sm">Ir a RUTAS AI</Button>
              </Link>
            }
          />
        ) : null}

        {itinerariesQuery.data && itinerariesQuery.data.items.length > 0 ? (
          <div className="grid gap-4 md:grid-cols-2">
            {itinerariesQuery.data.items.map((it) => (
              <Card key={it.id} className="p-5">
                <div className="mb-2 flex flex-wrap gap-1.5">
                  <Badge variant="ampay">{it.dias} días</Badge>
                  <Badge variant="neutral" className="capitalize">
                    {it.presupuesto}
                  </Badge>
                  {it.generado_por_ia ? <GeneratedByAIBadge /> : null}
                </div>
                <h3 className="text-lg font-bold text-piedra-900">{it.titulo}</h3>
                <p className="mt-1 text-xs text-piedra-800/80">
                  {it.detalles.length} actividades registradas
                </p>
                <div className="mt-4">
                  <Link to={`/itinerarios/${it.id}`}>
                    <Button variant="outline" size="sm">
                      Ver detalle por días
                    </Button>
                  </Link>
                </div>
              </Card>
            ))}
          </div>
        ) : null}
      </section>

      <section className="mt-12" aria-label="Mis favoritos">
        <h2 className="mb-4 inline-flex items-center gap-2 text-xl font-bold text-piedra-900">
          <Heart className="h-5 w-5 text-terracota-600" aria-hidden="true" />
          Destinos y servicios favoritos ({favoritesQuery.data?.total ?? 0})
        </h2>

        {favoritesQuery.isLoading ? <Skeleton className="h-32 w-full" /> : null}
        {favoritesQuery.isError ? (
          <Alert tone="error">No pudimos cargar tus favoritos.</Alert>
        ) : null}

        {favoritesQuery.data && favoritesQuery.data.items.length === 0 ? (
          <EmptyState
            title="Sin favoritos guardados"
            description="Explora destinos y servicios en Apurímac y guárdalos aquí para revisarlos después."
            action={
              <Link to="/explorar">
                <Button size="sm">Explorar catálogo</Button>
              </Link>
            }
          />
        ) : null}

        {favoritesQuery.data && favoritesQuery.data.items.length > 0 ? (
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {favoritesQuery.data.items.map((fav) => (
              <Card key={fav.id} className="overflow-hidden">
                {fav.imagen_url ? (
                  <img
                    src={resolveMediaUrl(fav.imagen_url)}
                    alt={fav.nombre_item}
                    loading="lazy"
                    className="h-36 w-full object-cover"
                  />
                ) : null}
                <div className="p-4">
                  <div className="mb-2 flex flex-wrap gap-1.5">
                    <Badge variant="ampay" className="capitalize">
                      {fav.tipo_item} · {fav.categoria}
                    </Badge>
                    {fav.es_dato_de_prueba ? <TestDataBadge /> : null}
                  </div>
                  <h3 className="font-bold text-piedra-900">{fav.nombre_item}</h3>
                  <p className="text-xs text-piedra-800/80">{fav.distrito}</p>
                  {fav.precio_referencial_texto ? (
                    <p className="mt-1 text-xs font-semibold text-ampay-700">
                      {fav.precio_referencial_texto}
                    </p>
                  ) : null}
                  <div className="mt-4 flex items-center justify-between">
                    {fav.destino_id ? (
                      <Link
                        to={`/destinos/${fav.destino_id}`}
                        className="text-xs font-bold text-ampay-700 hover:underline"
                      >
                        Ver destino →
                      </Link>
                    ) : (
                      <span />
                    )}
                    <Button
                      variant="ghost"
                      size="sm"
                      aria-label={`Quitar ${fav.nombre_item} de favoritos`}
                      onClick={() => deleteFavoriteMutation.mutate(fav.id)}
                    >
                      <Trash2 className="h-4 w-4 text-red-700" aria-hidden="true" />
                    </Button>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        ) : null}
      </section>
    </main>
  );
}
