import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Flag, Star } from 'lucide-react';
import { useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import { Alert } from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import { ApiClientError } from '../../lib/api/client';
import { reviewsApi } from '../../lib/api/reviews';
import { useAuth } from '../auth/auth-context';

export function ReviewSection({ serviceId }: { serviceId: string }) {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState('');
  const [feedback, setFeedback] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const reviewsQuery = useQuery({
    queryKey: ['reviews', serviceId],
    queryFn: () => reviewsApi.listByService(serviceId),
  });

  const createMutation = useMutation({
    mutationFn: () =>
      reviewsApi.create(serviceId, { calificacion: rating, comentario: comment }),
    onSuccess: () => {
      setComment('');
      setFeedback('Tu opinión fue publicada.');
      setErrorMsg(null);
      void queryClient.invalidateQueries({ queryKey: ['reviews', serviceId] });
    },
    onError: (err) => {
      setErrorMsg(err instanceof ApiClientError ? err.message : 'No se pudo publicar tu opinión.');
    },
  });

  const reportMutation = useMutation({
    mutationFn: (reviewId: string) =>
      reviewsApi.report(reviewId, { motivo: 'Contenido reportado desde ficha pública' }),
    onSuccess: () => {
      setFeedback('Opinión reportada para revisión.');
      void queryClient.invalidateQueries({ queryKey: ['reviews', serviceId] });
    },
  });

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (comment.trim().length < 5) {
      setErrorMsg('Escribe al menos 5 caracteres en tu comentario.');
      return;
    }
    createMutation.mutate();
  };

  return (
    <div className="mt-4 border-t border-piedra-200 pt-4">
      <div className="mb-3 flex items-center justify-between">
        <p className="text-xs font-bold uppercase tracking-wide text-piedra-800/80">
          Opiniones de viajeros ({reviewsQuery.data?.total ?? 0})
        </p>
        {reviewsQuery.data?.rating_promedio ? (
          <span className="inline-flex items-center gap-1 text-xs font-bold text-ocre-700">
            <Star className="h-3.5 w-3.5 fill-ocre-500 text-ocre-500" aria-hidden="true" />
            {reviewsQuery.data.rating_promedio.toFixed(1)} / 5
          </span>
        ) : null}
      </div>

      {feedback ? (
        <Alert tone="success" className="mb-3 py-2 text-xs">
          {feedback}
        </Alert>
      ) : null}
      {errorMsg ? (
        <Alert tone="error" className="mb-3 py-2 text-xs">
          {errorMsg}
        </Alert>
      ) : null}

      {reviewsQuery.data && reviewsQuery.data.items.length > 0 ? (
        <ul className="space-y-2.5">
          {reviewsQuery.data.items.slice(0, 3).map((rev) => (
            <li key={rev.id} className="rounded-xl bg-piedra-50 p-3 text-xs">
              <div className="flex items-center justify-between">
                <span className="font-bold text-piedra-900">{rev.autor_nombre}</span>
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-ocre-700">{rev.calificacion} ★</span>
                  {user ? (
                    <button
                      type="button"
                      onClick={() => reportMutation.mutate(rev.id)}
                      className="inline-flex items-center gap-1 text-[11px] text-piedra-800/70 hover:text-terracota-700"
                      title="Reportar opinión"
                    >
                      <Flag className="h-3 w-3" aria-hidden="true" />
                      Reportar
                    </button>
                  ) : null}
                </div>
              </div>
              <p className="mt-1 text-piedra-800">{rev.comentario}</p>
            </li>
          ))}
        </ul>
      ) : (
        <p className="text-xs text-piedra-800/70">Aún no hay opiniones registradas.</p>
      )}

      {user ? (
        <form onSubmit={handleSubmit} className="mt-3 flex flex-col gap-2 sm:flex-row">
          <select
            aria-label="Calificación"
            value={rating}
            onChange={(e) => setRating(Number(e.target.value))}
            className="rounded-xl border border-piedra-200 bg-white px-2.5 py-2 text-xs"
          >
            <option value={5}>5 ★</option>
            <option value={4}>4 ★</option>
            <option value={3}>3 ★</option>
            <option value={2}>2 ★</option>
            <option value={1}>1 ★</option>
          </select>
          <input
            type="text"
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            placeholder="Comparte tu experiencia..."
            className="flex-1 rounded-xl border border-piedra-200 bg-white px-3 py-2 text-xs"
          />
          <Button type="submit" size="sm" isLoading={createMutation.isPending}>
            Opinar
          </Button>
        </form>
      ) : (
        <p className="mt-2 text-xs text-piedra-800/75">
          <Link to="/login" className="font-semibold text-ampay-700 hover:underline">
            Inicia sesión
          </Link>{' '}
          para dejar una opinión.
        </p>
      )}
    </div>
  );
}
