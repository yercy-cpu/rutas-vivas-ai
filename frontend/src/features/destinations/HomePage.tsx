import { useQuery } from '@tanstack/react-query';
import { CalendarDays, Compass, Search, Sparkles } from 'lucide-react';
import { useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Alert } from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { CardGridSkeleton } from '../../components/ui/Skeleton';
import { destinationsApi } from '../../lib/api/destinations';
import { metricsApi } from '../../lib/api/metrics';
import { DestinationCard } from './DestinationCard';

export function HomePage() {
  const [searchTerm, setSearchTerm] = useState('');
  const navigate = useNavigate();

  const destinationsQuery = useQuery({
    queryKey: ['destinations', 'featured'],
    queryFn: () => destinationsApi.list({ page: 1, page_size: 6 }),
  });

  const metricsQuery = useQuery({
    queryKey: ['metrics'],
    queryFn: () => metricsApi.getMetrics(),
  });

  const handleSearch = (e: FormEvent) => {
    e.preventDefault();
    const trimmed = searchTerm.trim();
    navigate(trimmed ? `/explorar?q=${encodeURIComponent(trimmed)}` : '/explorar');
  };

  return (
    <main>
      <section className="relative overflow-hidden bg-gradient-to-br from-ampay-900 via-ampay-800 to-ampay-700 text-white">
        <div className="mx-auto max-w-7xl px-4 py-14 sm:px-6 sm:py-20 lg:px-8">
          <div className="max-w-3xl">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3.5 py-1 text-xs font-semibold tracking-wide text-amber-200 backdrop-blur">
              <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
              Turismo inteligente en Apurímac · SLAY HACKS 2026
            </span>
            <h1 className="mt-4 text-3xl font-extrabold tracking-tight sm:text-5xl">
              Descubre Apurímac, vive cada historia
            </h1>
            <p className="mt-4 text-base text-ampay-50/90 sm:text-lg">
              Centralizamos destinos reales, guías locales, hospedajes, gastronomía y experiencias
              culturales de Apurímac. Planifica rutas por días con IA respaldada 100% por nuestro
              catálogo verificado.
            </p>

            <form
              onSubmit={handleSearch}
              className="mt-7 flex flex-col gap-3 rounded-2xl bg-white p-2 shadow-lg sm:flex-row"
            >
              <label htmlFor="hero-search" className="sr-only">
                Buscar destinos o experiencias en Apurímac
              </label>
              <div className="relative flex-1">
                <Search
                  className="pointer-events-none absolute left-3.5 top-1/2 h-5 w-5 -translate-y-1/2 text-piedra-800/50"
                  aria-hidden="true"
                />
                <input
                  id="hero-search"
                  type="text"
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  placeholder="Busca Ampay, Saywite, Pacucha, Abancay..."
                  className="w-full rounded-xl py-3 pl-11 pr-4 text-sm text-piedra-900 placeholder:text-piedra-800/50 focus:outline-none"
                />
              </div>
              <Button type="submit" size="lg" className="shrink-0">
                Explorar destinos
              </Button>
            </form>

            <div className="mt-6 flex flex-wrap gap-3">
              <Link to="/asistente">
                <Button variant="secondary" size="md">
                  <Sparkles className="h-4 w-4" aria-hidden="true" />
                  Consultar a RUTAS AI
                </Button>
              </Link>
              <Link to="/planificador">
                <Button
                  variant="outline"
                  size="md"
                  className="border-white/30 bg-white/10 text-white hover:bg-white/20"
                >
                  <CalendarDays className="h-4 w-4" aria-hidden="true" />
                  Planificador por días
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </section>

      {metricsQuery.data ? (
        <section
          aria-label="Indicadores del prototipo"
          className="relative z-10 mx-auto -mt-7 max-w-7xl px-4 sm:px-6 lg:px-8"
        >
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            <Card className="p-4 text-center">
              <p className="text-2xl font-extrabold text-ampay-700">
                {metricsQuery.data.total_destinos_publicados}
              </p>
              <p className="text-xs font-medium text-piedra-800/80">Destinos en catálogo</p>
            </Card>
            <Card className="p-4 text-center">
              <p className="text-2xl font-extrabold text-terracota-600">
                {metricsQuery.data.total_servicios_publicados}
              </p>
              <p className="text-xs font-medium text-piedra-800/80">Servicios locales</p>
            </Card>
            <Card className="p-4 text-center">
              <p className="text-2xl font-extrabold text-ampay-700">
                {metricsQuery.data.total_itinerarios_guardados}
              </p>
              <p className="text-xs font-medium text-piedra-800/80">Itinerarios guardados</p>
            </Card>
            <Card className="p-4 text-center">
              <p className="text-2xl font-extrabold text-ocre-700">
                {metricsQuery.data.porcentaje_ia_respaldada_catalogo}%
              </p>
              <p className="text-xs font-medium text-piedra-800/80">IA respaldada por catálogo</p>
            </Card>
          </div>
        </section>
      ) : null}

      <section className="mx-auto max-w-7xl px-4 pt-12 sm:px-6 lg:px-8">
        <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
          <div>
            <h2 className="text-2xl font-extrabold text-piedra-900">
              Destinos destacados de Apurímac
            </h2>
            <p className="mt-1 text-sm text-piedra-800/80">
              Información trazable con fuente declarada y tarifas referenciales.
            </p>
          </div>
          <Link to="/explorar">
            <Button variant="outline" size="sm">
              <Compass className="h-4 w-4" aria-hidden="true" />
              Ver todo el catálogo
            </Button>
          </Link>
        </div>

        {destinationsQuery.isLoading ? <CardGridSkeleton count={6} /> : null}

        {destinationsQuery.isError ? (
          <Alert tone="error" title="No pudimos cargar los destinos">
            No pudimos conectar con el servidor en este momento. Intenta nuevamente en unos segundos.
          </Alert>
        ) : null}

        {destinationsQuery.data ? (
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {destinationsQuery.data.items.map((dest) => (
              <DestinationCard key={dest.id} destination={dest} />
            ))}
          </div>
        ) : null}
      </section>
    </main>
  );
}
