import { useMutation } from '@tanstack/react-query';
import { BookmarkCheck, CalendarDays, Clock, Sparkles } from 'lucide-react';
import { useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Alert } from '../../components/ui/Alert';
import { Badge } from '../../components/ui/Badge';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { EmptyState } from '../../components/ui/EmptyState';
import {
  EstimateBadge,
  ReferentialPriceBadge,
  TestDataBadge,
} from '../../components/ui/TrustBadges';
import { ApiClientError } from '../../lib/api/client';
import { itinerariesApi } from '../../lib/api/itineraries';
import type { BudgetLevel } from '../../types/catalog';
import type { RecommendationResult } from '../../types/itinerary';
import { useAuth } from '../auth/auth-context';

const INTEREST_OPTIONS = [
  { id: 'naturaleza', label: 'Naturaleza' },
  { id: 'cultura', label: 'Cultura' },
  { id: 'arqueologia', label: 'Arqueología' },
  { id: 'termal', label: 'Termales' },
  { id: 'aventura', label: 'Aventura' },
  { id: 'gastronomia', label: 'Gastronomía' },
];

export function PlannerPage() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [dias, setDias] = useState(2);
  const [presupuesto, setPresupuesto] = useState<BudgetLevel>('moderado');
  const [zona, setZona] = useState('Abancay');
  const [intereses, setIntereses] = useState<string[]>(['naturaleza', 'cultura']);
  const [plan, setPlan] = useState<RecommendationResult | null>(null);
  const [saveMessage, setSaveMessage] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const suggestMutation = useMutation({
    mutationFn: () =>
      itinerariesApi.suggest({
        dias,
        presupuesto,
        zona: zona.trim() || null,
        intereses,
      }),
    onSuccess: (data) => {
      setPlan(data);
      setSaveMessage(null);
      setErrorMsg(null);
    },
    onError: (err) => {
      setErrorMsg(
        err instanceof ApiClientError ? err.message : 'No pudimos armar la ruta sugerida.',
      );
    },
  });

  const saveMutation = useMutation({
    mutationFn: async () => {
      if (!plan) throw new Error('Sin plan generado');
      const detalles = plan.itinerario_sugerido.flatMap((day) =>
        day.actividades.map((act) => ({
          dia: day.dia,
          orden: act.orden,
          bloque_horario: act.bloque_horario,
          destino_id: act.destino_id,
          servicio_id: act.servicio_id,
          titulo_actividad: act.nombre,
          motivo_recomendacion: act.motivo_recomendacion,
          tiempo_traslado_texto: act.tiempo_traslado,
          traslado_es_estimacion: act.traslado_es_estimacion,
          costo_referencial_estimado:
            act.costo_referencial_estimado !== null
              ? Number(act.costo_referencial_estimado)
              : null,
          notas_practicas: act.notas_practicas,
        })),
      );
      return itinerariesApi.create({
        titulo: `Ruta ${dias} días en ${zona || 'Apurímac'} (${intereses.join(', ')})`,
        dias,
        presupuesto,
        intereses,
        zona_preferida: zona || null,
        generado_por_ia: false,
        advertencias: plan.advertencias,
        detalles,
      });
    },
    onSuccess: (saved) => {
      setSaveMessage('Itinerario guardado en tu cuenta.');
      navigate(`/itinerarios/${saved.id}`);
    },
    onError: (err) => {
      setErrorMsg(err instanceof ApiClientError ? err.message : 'No se pudo guardar el itinerario.');
    },
  });

  const toggleInterest = (id: string) => {
    setIntereses((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id],
    );
  };

  const handleGenerate = (e: FormEvent) => {
    e.preventDefault();
    if (intereses.length === 0) {
      setErrorMsg('Selecciona al menos un interés para generar tu ruta.');
      return;
    }
    suggestMutation.mutate();
  };

  const handleSave = () => {
    if (!user) {
      navigate('/login', { state: { from: '/planificador' } });
      return;
    }
    saveMutation.mutate();
  };

  return (
    <main className="mx-auto max-w-6xl px-4 py-10 sm:px-6 lg:px-8">
      <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-extrabold text-piedra-900">Planificador visual por días</h1>
          <p className="mt-1 text-sm text-piedra-800/80">
            Arma una ruta estructurada sobre el catálogo real de Apurímac sin costos ni horarios
            inventados.
          </p>
        </div>
        <Link to="/asistente">
          <Button variant="outline" size="sm">
            <Sparkles className="h-4 w-4 text-terracota-600" aria-hidden="true" />
            Prefiero conversar con RUTAS AI
          </Button>
        </Link>
      </div>

      <div className="grid gap-8 lg:grid-cols-12">
        <Card className="h-fit p-6 lg:col-span-4">
          <form onSubmit={handleGenerate} className="space-y-4">
            <div>
              <label htmlFor="plan-zona" className="mb-1 block text-sm font-semibold text-piedra-900">
                Zona base o provincia
              </label>
              <select
                id="plan-zona"
                value={zona}
                onChange={(e) => setZona(e.target.value)}
                className="w-full rounded-xl border border-piedra-200 bg-white px-3.5 py-2.5 text-sm"
              >
                <option value="Abancay">Abancay (Ampay, Saywite, Cconoc)</option>
                <option value="Andahuaylas">Andahuaylas (Pacucha, Sóndor, Pampachiri)</option>
                <option value="Chalhuanca">Aymaraes / Chalhuanca</option>
                <option value="">Todo Apurímac</option>
              </select>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label
                  htmlFor="plan-dias"
                  className="mb-1 block text-sm font-semibold text-piedra-900"
                >
                  Días
                </label>
                <input
                  id="plan-dias"
                  type="number"
                  min={1}
                  max={7}
                  value={dias}
                  onChange={(e) => setDias(Math.min(7, Math.max(1, Number(e.target.value) || 1)))}
                  className="w-full rounded-xl border border-piedra-200 px-3 py-2 text-sm"
                />
              </div>

              <div>
                <label
                  htmlFor="plan-budget"
                  className="mb-1 block text-sm font-semibold text-piedra-900"
                >
                  Presupuesto
                </label>
                <select
                  id="plan-budget"
                  value={presupuesto}
                  onChange={(e) => setPresupuesto(e.target.value as BudgetLevel)}
                  className="w-full rounded-xl border border-piedra-200 bg-white px-3 py-2 text-sm"
                >
                  <option value="bajo">Bajo</option>
                  <option value="moderado">Moderado</option>
                  <option value="alto">Alto</option>
                </select>
              </div>
            </div>

            <div>
              <p className="mb-2 text-sm font-semibold text-piedra-900">Intereses</p>
              <div className="flex flex-wrap gap-2">
                {INTEREST_OPTIONS.map((opt) => {
                  const active = intereses.includes(opt.id);
                  return (
                    <button
                      key={opt.id}
                      type="button"
                      aria-pressed={active}
                      onClick={() => toggleInterest(opt.id)}
                      className={`rounded-full border px-3 py-1.5 text-xs font-semibold transition-colors ${
                        active
                          ? 'border-ampay-700 bg-ampay-700 text-white'
                          : 'border-piedra-200 bg-white text-piedra-800 hover:bg-piedra-100'
                      }`}
                    >
                      {opt.label}
                    </button>
                  );
                })}
              </div>
            </div>

            {errorMsg ? <Alert tone="error">{errorMsg}</Alert> : null}

            <Button type="submit" className="w-full" isLoading={suggestMutation.isPending}>
              <CalendarDays className="h-4 w-4" aria-hidden="true" />
              Generar propuesta por días
            </Button>
          </form>
        </Card>

        <section className="space-y-5 lg:col-span-8" aria-label="Propuesta de itinerario">
          {!plan && !suggestMutation.isPending ? (
            <EmptyState
              title="Configura tu viaje y genera tu ruta"
              description="Selecciona la cantidad de días, presupuesto e intereses para ver actividades reales del catálogo de Apurímac."
            />
          ) : null}

          {saveMessage ? <Alert tone="success">{saveMessage}</Alert> : null}

          {plan ? (
            <>
              <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-piedra-200 bg-white p-4">
                <div>
                  <p className="text-sm font-bold text-piedra-900">
                    Propuesta de {plan.itinerario_sugerido.length} jornadas respaldada por catálogo
                  </p>
                  <p className="text-xs text-piedra-800/75">
                    {plan.referencias.length} fuentes del catálogo incluidas
                  </p>
                </div>
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={handleSave}
                  isLoading={saveMutation.isPending}
                >
                  <BookmarkCheck className="h-4 w-4" aria-hidden="true" />
                  Guardar itinerario
                </Button>
              </div>

              {plan.itinerario_sugerido.map((day) => (
                <Card key={day.dia} className="p-5">
                  <div className="mb-4 flex items-center gap-2 border-b border-piedra-200 pb-3">
                    <span className="flex h-8 w-8 items-center justify-center rounded-full bg-ampay-700 text-sm font-bold text-white">
                      {day.dia}
                    </span>
                    <h2 className="text-lg font-extrabold text-piedra-900">{day.resumen_dia}</h2>
                  </div>

                  <div className="space-y-4">
                    {day.actividades.map((act) => (
                      <div
                        key={`${day.dia}-${act.orden}-${act.nombre}`}
                        className="rounded-xl border border-piedra-200 bg-piedra-50 p-4"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="flex flex-wrap items-center gap-1.5">
                            <Badge variant="neutral" className="uppercase">
                              {act.bloque_horario === 'manana' ? 'Mañana' : act.bloque_horario}
                            </Badge>
                            <Badge variant="ampay" className="capitalize">
                              {act.tipo} · {act.categoria}
                            </Badge>
                            <ReferentialPriceBadge />
                            {act.traslado_es_estimacion ? <EstimateBadge /> : null}
                            {act.es_dato_de_prueba ? <TestDataBadge /> : null}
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

                        <h3 className="mt-2 text-base font-bold text-piedra-900">{act.nombre}</h3>
                        <p className="mt-1 text-xs text-piedra-800">{act.motivo_recomendacion}</p>

                        <div className="mt-3 grid gap-2 text-xs text-piedra-800 sm:grid-cols-3">
                          <p>
                            <strong>Tarifa:</strong> {act.precio_referencial}
                          </p>
                          <p>
                            <strong>Horario:</strong> {act.horario_referencial}
                          </p>
                          <p className="inline-flex items-center gap-1">
                            <Clock className="h-3.5 w-3.5 text-terracota-600" aria-hidden="true" />
                            <span>{act.tiempo_traslado}</span>
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>
                </Card>
              ))}

              <Alert tone="warning" title="Confirmación y transparencia">
                <ul className="list-disc space-y-1 pl-4 text-xs">
                  {plan.advertencias.map((adv) => (
                    <li key={adv}>{adv}</li>
                  ))}
                </ul>
              </Alert>
            </>
          ) : null}
        </section>
      </div>
    </main>
  );
}
