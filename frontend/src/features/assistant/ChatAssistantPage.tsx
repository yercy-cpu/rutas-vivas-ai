import { useMutation } from '@tanstack/react-query';
import { BookmarkCheck, ExternalLink, Send, Sparkles } from 'lucide-react';
import { useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Alert } from '../../components/ui/Alert';
import { Badge } from '../../components/ui/Badge';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import {
  EstimateBadge,
  GeneratedByAIBadge,
  ReferentialPriceBadge,
  TestDataBadge,
} from '../../components/ui/TrustBadges';
import { assistantApi } from '../../lib/api/assistant';
import { ApiClientError } from '../../lib/api/client';
import { itinerariesApi } from '../../lib/api/itineraries';
import type { AIChatResponse, ExtractedPreferences } from '../../types/assistant';
import { useAuth } from '../auth/auth-context';

interface ChatTurn {
  id: string;
  userPrompt: string;
  reply: AIChatResponse;
}

const SUGGESTED_PROMPTS = [
  'Llego a Abancay por 2 días, presupuesto moderado, me interesa naturaleza y cultura',
  'Viaje en familia de 3 días por Andahuaylas y Pacucha con presupuesto bajo',
  'Escapada de 1 día con aguas termales y gastronomía desde Abancay',
];

export function ChatAssistantPage() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [input, setInput] = useState('');
  const [turns, setTurns] = useState<ChatTurn[]>([]);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [savedBanner, setSavedBanner] = useState<string | null>(null);

  const chatMutation = useMutation({
    mutationFn: (payload: {
      mensaje: string;
      preferencias_previas?: ExtractedPreferences | null;
    }) => assistantApi.chat(payload),
    onSuccess: (reply, variables) => {
      setTurns((prev) => [
        ...prev,
        { id: String(Date.now()), userPrompt: variables.mensaje, reply },
      ]);
      setInput('');
      setErrorMsg(null);
    },
    onError: (err) => {
      setErrorMsg(
        err instanceof ApiClientError
          ? err.message
          : 'No pudimos consultar al asistente en este momento.',
      );
    },
  });

  const saveItineraryMutation = useMutation({
    mutationFn: (reply: AIChatResponse) => {
      const detalles = reply.itinerario_sugerido.flatMap((day) =>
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

      const prefs = reply.preferencias_extraidas;
      const presupuesto = prefs?.presupuesto ?? 'moderado';
      const intereses =
        prefs?.intereses && prefs.intereses.length > 0
          ? prefs.intereses
          : ['naturaleza', 'cultura'];
      const zonaPreferida = prefs?.zona ?? null;
      const titulo = zonaPreferida
        ? `Ruta RUTAS AI en ${zonaPreferida} (${reply.itinerario_sugerido.length} días)`
        : `Itinerario RUTAS AI (${reply.itinerario_sugerido.length} días)`;

      return itinerariesApi.create({
        titulo,
        dias: reply.itinerario_sugerido.length,
        presupuesto,
        intereses,
        zona_preferida: zonaPreferida,
        generado_por_ia: true,
        advertencias: reply.advertencias,
        detalles,
      });
    },
    onSuccess: (saved) => {
      setSavedBanner('Itinerario guardado correctamente.');
      navigate(`/itinerarios/${saved.id}`);
    },
    onError: (err) => {
      setErrorMsg(err instanceof ApiClientError ? err.message : 'No se pudo guardar la ruta.');
    },
  });

  const sendMessage = (text: string) => {
    const trimmed = text.trim();
    if (trimmed.length < 3) {
      setErrorMsg('Escribe al menos 3 caracteres para consultar al asistente.');
      return;
    }
    if (!user) {
      navigate('/login', { state: { from: '/asistente' } });
      return;
    }
    const lastTurn = turns[turns.length - 1];
    const preferencias_previas = lastTurn?.reply.requiere_aclaracion
      ? (lastTurn.reply.preferencias_extraidas ?? null)
      : null;
    chatMutation.mutate({ mensaje: trimmed, preferencias_previas });
  };

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    sendMessage(input);
  };

  return (
    <main className="mx-auto max-w-5xl px-4 py-10 sm:px-6 lg:px-8">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="mb-2 flex items-center gap-2">
            <GeneratedByAIBadge />
            <Badge variant="ampay">Respaldado por catálogo real</Badge>
          </div>
          <h1 className="text-3xl font-extrabold text-piedra-900">Asistente RUTAS AI</h1>
          <p className="mt-1 text-sm text-piedra-800/80">
            Orientación inteligente basada únicamente en destinos y servicios registrados en
            Apurímac. Nunca inventa tarifas ni confirma reservas.
          </p>
        </div>
        {turns.length > 0 ? (
          <Button
            variant="outline"
            size="sm"
            onClick={() => {
              setTurns([]);
              setErrorMsg(null);
              setSavedBanner(null);
            }}
          >
            Nueva consulta
          </Button>
        ) : null}
      </div>

      {!user ? (
        <Alert tone="info" title="Inicia sesión para chatear con RUTAS AI" className="mb-6">
          Para proteger tu historial y aplicar límites de uso justo,{' '}
          <Link to="/login" className="font-bold underline">
            ingresa con tu cuenta o demo visitante
          </Link>
          .
        </Alert>
      ) : null}

      <div className="mb-6">
        <p className="mb-2 text-xs font-bold uppercase tracking-wide text-piedra-800/75">
          Preguntas sugeridas para probar
        </p>
        <div className="flex flex-wrap gap-2">
          {SUGGESTED_PROMPTS.map((prompt) => (
            <button
              key={prompt}
              type="button"
              onClick={() => {
                setInput(prompt);
                if (user) {
                  sendMessage(prompt);
                }
              }}
              className="rounded-xl border border-piedra-200 bg-white px-3.5 py-2 text-left text-xs font-medium text-piedra-900 transition-colors hover:border-ampay-700 hover:bg-ampay-50"
            >
              &ldquo;{prompt}&rdquo;
            </button>
          ))}
        </div>
      </div>

      {errorMsg ? (
        <Alert tone="error" className="mb-5">
          {errorMsg}
        </Alert>
      ) : null}

      {savedBanner ? (
        <Alert tone="success" className="mb-5">
          {savedBanner}
        </Alert>
      ) : null}

      <div className="space-y-6">
        {turns.map((turn) => {
          const estimatedTotal = turn.reply.itinerario_sugerido
            .flatMap((day) => day.actividades)
            .reduce((acc, act) => {
              const cost =
                act.costo_referencial_estimado !== null
                  ? Number(act.costo_referencial_estimado)
                  : NaN;
              return Number.isFinite(cost) ? acc + cost : acc;
            }, 0);

          return (
          <div key={turn.id} className="space-y-4">
            <div className="ml-auto max-w-2xl rounded-2xl bg-ampay-700 px-4 py-3 text-sm text-white shadow-sm">
              {turn.userPrompt}
            </div>

            <Card className="p-5 sm:p-6">
              <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-2">
                  <Sparkles className="h-4 w-4 text-terracota-600" aria-hidden="true" />
                  <span className="text-sm font-bold text-piedra-900">RUTAS AI</span>
                  <GeneratedByAIBadge />
                  {turn.reply.modo_motor === 'gemini' ? (
                    <Badge variant="ampay">Gemini Live</Badge>
                  ) : (
                    <Badge variant="neutral">Modo Fallback Determinista</Badge>
                  )}
                </div>

                {turn.reply.itinerario_sugerido.length > 0 ? (
                  <div className="flex flex-wrap items-center gap-2">
                    {estimatedTotal > 0 ? (
                      <span className="rounded-full bg-piedra-100 px-3 py-1 text-xs font-semibold text-piedra-900">
                        Presupuesto ref. estimado: S/ {estimatedTotal.toFixed(0)}
                      </span>
                    ) : null}
                    <Button
                      variant="secondary"
                      size="sm"
                      onClick={() => saveItineraryMutation.mutate(turn.reply)}
                      isLoading={saveItineraryMutation.isPending}
                    >
                      <BookmarkCheck className="h-4 w-4" aria-hidden="true" />
                      Guardar este itinerario
                    </Button>
                  </div>
                ) : null}
              </div>

              <p className="whitespace-pre-line text-sm leading-relaxed text-piedra-900">
                {turn.reply.mensaje}
              </p>

              {turn.reply.itinerario_sugerido.length > 0 ? (
                <div className="mt-5 space-y-4">
                  {turn.reply.itinerario_sugerido.map((day) => (
                    <div
                      key={day.dia}
                      className="rounded-2xl border border-piedra-200 bg-piedra-50 p-4"
                    >
                      <h2 className="mb-3 text-base font-extrabold text-piedra-900">
                        {day.resumen_dia}
                      </h2>
                      <div className="space-y-3">
                        {day.actividades.map((act) => (
                          <div
                            key={`${day.dia}-${act.orden}-${act.nombre}`}
                            className="rounded-xl border border-piedra-200 bg-white p-3.5"
                          >
                            <div className="flex flex-wrap items-center justify-between gap-2">
                              <div className="flex flex-wrap gap-1.5">
                                <Badge variant="neutral" className="uppercase">
                                  {act.bloque_horario === 'manana'
                                    ? 'Mañana'
                                    : act.bloque_horario}
                                </Badge>
                                <ReferentialPriceBadge />
                                {act.traslado_es_estimacion ? <EstimateBadge /> : null}
                                {act.es_dato_de_prueba ? <TestDataBadge /> : null}
                              </div>

                              {act.destino_id ? (
                                <Link
                                  to={`/destinos/${act.destino_id}`}
                                  className="inline-flex items-center gap-1 text-xs font-bold text-ampay-700 hover:underline"
                                >
                                  Ver destino
                                  <ExternalLink className="h-3 w-3" aria-hidden="true" />
                                </Link>
                              ) : null}
                            </div>
                            <h3 className="mt-2 text-sm font-bold text-piedra-900">{act.nombre}</h3>
                            <p className="mt-1 text-xs text-piedra-800">
                              {act.motivo_recomendacion}
                            </p>
                            <p className="mt-2 text-xs text-piedra-800/80">
                              <strong>Tarifa:</strong> {act.precio_referencial} ·{' '}
                              <strong>Traslado:</strong> {act.tiempo_traslado}
                            </p>
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              ) : null}

              {turn.reply.referencias.length > 0 ? (
                <div className="mt-5 border-t border-piedra-200 pt-4">
                  <p className="mb-2 text-xs font-bold uppercase text-piedra-800/75">
                    Fuentes verificadas del catálogo
                  </p>
                  <div className="flex flex-wrap gap-2">
                    {turn.reply.referencias.map((ref) =>
                      ref.tipo === 'destino' ? (
                        <Link
                          key={`${ref.tipo}-${ref.id}`}
                          to={`/destinos/${ref.id}`}
                          className="inline-flex items-center gap-1.5 rounded-full border border-ampay-100 bg-ampay-50 px-3 py-1 text-xs font-semibold text-ampay-800 hover:bg-ampay-100"
                        >
                          {ref.nombre}
                          <ExternalLink className="h-3 w-3" aria-hidden="true" />
                        </Link>
                      ) : (
                        <span
                          key={`${ref.tipo}-${ref.id}`}
                          className="inline-flex items-center gap-1.5 rounded-full border border-piedra-200 bg-piedra-100 px-3 py-1 text-xs font-semibold text-piedra-800"
                        >
                          {ref.nombre} ({ref.fuente})
                        </span>
                      ),
                    )}
                  </div>
                </div>
              ) : null}

              {turn.reply.advertencias.length > 0 ? (
                <Alert tone="warning" className="mt-4">
                  <ul className="list-disc space-y-0.5 pl-4 text-xs">
                    {turn.reply.advertencias.map((adv) => (
                      <li key={adv}>{adv}</li>
                    ))}
                  </ul>
                </Alert>
              ) : null}
            </Card>
          </div>
          );
        })}
      </div>

      <form
        onSubmit={handleSubmit}
        className="sticky bottom-4 mt-8 flex flex-col gap-2 rounded-2xl border border-piedra-200 bg-white p-3 shadow-lg sm:flex-row"
      >
        <label htmlFor="ai-chat-input" className="sr-only">
          Escribe tu consulta para RUTAS AI
        </label>
        <input
          id="ai-chat-input"
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ej. Llego a Abancay por 2 días, presupuesto moderado, naturaleza y cultura..."
          className="flex-1 rounded-xl border border-piedra-200 px-4 py-2.5 text-sm"
        />
        <Button type="submit" isLoading={chatMutation.isPending}>
          <Send className="h-4 w-4" aria-hidden="true" />
          Consultar
        </Button>
      </form>
    </main>
  );
}
