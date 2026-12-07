import { useQuery } from '@tanstack/react-query';
import { Filter, Search, X } from 'lucide-react';
import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Alert } from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { CardGridSkeleton } from '../../components/ui/Skeleton';
import { destinationsApi } from '../../lib/api/destinations';
import { DestinationCard } from './DestinationCard';

const CATEGORIES = [
  { value: '', label: 'Todas las categorías' },
  { value: 'naturaleza', label: 'Naturaleza' },
  { value: 'arqueologia', label: 'Arqueología' },
  { value: 'cultura', label: 'Cultura' },
  { value: 'termal', label: 'Aguas termales' },
  { value: 'aventura', label: 'Aventura' },
  { value: 'gastronomia', label: 'Gastronomía' },
];

const DISTRICTS = [
  '',
  'Abancay',
  'Tamburco',
  'Curahuasi',
  'San Pedro de Cachora',
  'Pacucha',
  'Andahuaylas',
  'Pampachiri',
  'Chalhuanca',
  'Kishuará',
  'Huancarama',
];

export function ExplorerPage() {
  const [searchParams, setSearchParams] = useSearchParams();

  const [q, setQ] = useState(searchParams.get('q') ?? '');
  const [distrito, setDistrito] = useState(searchParams.get('distrito') ?? '');
  const [categoria, setCategoria] = useState(searchParams.get('categoria') ?? '');
  const [presupuesto, setPresupuesto] = useState(searchParams.get('presupuesto') ?? '');
  const [duracion, setDuracion] = useState(searchParams.get('duracion') ?? '');
  const [page, setPage] = useState(Number(searchParams.get('page') ?? '1') || 1);

  useEffect(() => {
    const next = new URLSearchParams();
    if (q.trim()) next.set('q', q.trim());
    if (distrito) next.set('distrito', distrito);
    if (categoria) next.set('categoria', categoria);
    if (presupuesto) next.set('presupuesto', presupuesto);
    if (duracion) next.set('duracion', duracion);
    if (page > 1) next.set('page', String(page));
    setSearchParams(next, { replace: true });
  }, [q, distrito, categoria, presupuesto, duracion, page, setSearchParams]);

  const query = useQuery({
    queryKey: ['destinations', 'explorer', { q, distrito, categoria, presupuesto, duracion, page }],
    queryFn: () =>
      destinationsApi.list({
        q,
        distrito,
        categoria,
        presupuesto,
        duracion,
        page,
        page_size: 9,
      }),
  });

  const resetFilters = () => {
    setQ('');
    setDistrito('');
    setCategoria('');
    setPresupuesto('');
    setDuracion('');
    setPage(1);
  };

  return (
    <main className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <div className="mb-8">
        <h1 className="text-3xl font-extrabold text-piedra-900">Explorar destinos de Apurímac</h1>
        <p className="mt-1 text-sm text-piedra-800/80">
          Filtra por distrito, categoría, presupuesto o duración sugerida.
        </p>
      </div>

      <section
        aria-label="Filtros del catálogo"
        className="mb-8 rounded-2xl border border-piedra-200 bg-white p-5 shadow-sm"
      >
        <div className="mb-3 flex items-center justify-between">
          <span className="inline-flex items-center gap-1.5 text-sm font-bold text-piedra-900">
            <Filter className="h-4 w-4 text-ampay-700" aria-hidden="true" />
            Filtros
          </span>
          <Button variant="ghost" size="sm" onClick={resetFilters}>
            <X className="h-4 w-4" aria-hidden="true" />
            Limpiar
          </Button>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
          <div>
            <label htmlFor="exp-q" className="mb-1 block text-xs font-semibold text-piedra-800">
              Buscar
            </label>
            <div className="relative">
              <Search
                className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-piedra-800/50"
                aria-hidden="true"
              />
              <input
                id="exp-q"
                type="text"
                value={q}
                onChange={(e) => {
                  setQ(e.target.value);
                  setPage(1);
                }}
                placeholder="Ampay, Saywite..."
                className="w-full rounded-xl border border-piedra-200 py-2 pl-9 pr-3 text-sm"
              />
            </div>
          </div>

          <div>
            <label htmlFor="exp-distrito" className="mb-1 block text-xs font-semibold text-piedra-800">
              Distrito
            </label>
            <select
              id="exp-distrito"
              value={distrito}
              onChange={(e) => {
                setDistrito(e.target.value);
                setPage(1);
              }}
              className="w-full rounded-xl border border-piedra-200 bg-white px-3 py-2 text-sm"
            >
              <option value="">Todos los distritos</option>
              {DISTRICTS.filter(Boolean).map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="exp-categoria" className="mb-1 block text-xs font-semibold text-piedra-800">
              Categoría
            </label>
            <select
              id="exp-categoria"
              value={categoria}
              onChange={(e) => {
                setCategoria(e.target.value);
                setPage(1);
              }}
              className="w-full rounded-xl border border-piedra-200 bg-white px-3 py-2 text-sm"
            >
              {CATEGORIES.map((c) => (
                <option key={c.value} value={c.value}>
                  {c.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="exp-presupuesto" className="mb-1 block text-xs font-semibold text-piedra-800">
              Presupuesto
            </label>
            <select
              id="exp-presupuesto"
              value={presupuesto}
              onChange={(e) => {
                setPresupuesto(e.target.value);
                setPage(1);
              }}
              className="w-full rounded-xl border border-piedra-200 bg-white px-3 py-2 text-sm"
            >
              <option value="">Cualquier presupuesto</option>
              <option value="bajo">Bajo</option>
              <option value="moderado">Moderado</option>
              <option value="alto">Alto</option>
            </select>
          </div>

          <div>
            <label htmlFor="exp-duracion" className="mb-1 block text-xs font-semibold text-piedra-800">
              Duración máx. (horas)
            </label>
            <select
              id="exp-duracion"
              value={duracion}
              onChange={(e) => {
                setDuracion(e.target.value);
                setPage(1);
              }}
              className="w-full rounded-xl border border-piedra-200 bg-white px-3 py-2 text-sm"
            >
              <option value="">Cualquier duración</option>
              <option value="2">Hasta 2 horas</option>
              <option value="4">Hasta 4 horas</option>
              <option value="6">Hasta 6 horas</option>
            </select>
          </div>
        </div>
      </section>

      {query.isLoading ? <CardGridSkeleton count={6} /> : null}

      {query.isError ? (
        <Alert tone="error" title="Error al cargar el explorador">
          No pudimos consultar el catálogo en este momento.
        </Alert>
      ) : null}

      {query.data && query.data.items.length === 0 ? (
        <EmptyState
          title="No encontramos destinos con esos filtros"
          description="Prueba ampliando el distrito, presupuesto o quitando alguno de los filtros."
          action={<Button onClick={resetFilters}>Ver todos los destinos</Button>}
        />
      ) : null}

      {query.data && query.data.items.length > 0 ? (
        <>
          <p className="mb-4 text-sm font-medium text-piedra-800/80">
            Mostrando {query.data.items.length} de {query.data.total} destinos disponibles
          </p>
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {query.data.items.map((dest) => (
              <DestinationCard key={dest.id} destination={dest} />
            ))}
          </div>

          {query.data.total_pages > 1 ? (
            <div className="mt-10 flex items-center justify-center gap-3">
              <Button
                variant="outline"
                size="sm"
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
              >
                Anterior
              </Button>
              <span className="text-sm font-semibold text-piedra-900">
                Página {query.data.page} de {query.data.total_pages}
              </span>
              <Button
                variant="outline"
                size="sm"
                disabled={page >= query.data.total_pages}
                onClick={() => setPage((p) => p + 1)}
              >
                Siguiente
              </Button>
            </div>
          ) : null}
        </>
      ) : null}
    </main>
  );
}
