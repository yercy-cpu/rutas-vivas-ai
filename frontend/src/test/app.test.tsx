import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it, vi } from 'vitest';
import {
  EstimateBadge,
  GeneratedByAIBadge,
  ReferentialPriceBadge,
  TestDataBadge,
} from '../components/ui/TrustBadges';
import { AuthProvider } from '../features/auth/AuthContext';
import { LoginPage } from '../features/auth/LoginPage';
import { DestinationCard } from '../features/destinations/DestinationCard';
import type { DestinationListItem } from '../types/catalog';

function renderWithProviders(ui: React.ReactNode) {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <AuthProvider>{ui}</AuthProvider>
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe('TrustBadges & DestinationCard', () => {
  it('muestra los badges obligatorios de transparencia', () => {
    render(
      <div>
        <TestDataBadge />
        <ReferentialPriceBadge />
        <GeneratedByAIBadge />
        <EstimateBadge />
      </div>,
    );

    expect(screen.getByText('Dato de prueba')).toBeInTheDocument();
    expect(screen.getByText('Precio referencial')).toBeInTheDocument();
    expect(screen.getByText('Generado por IA')).toBeInTheDocument();
    expect(screen.getByText('Estimación')).toBeInTheDocument();
  });

  it('renderiza la tarjeta de destino con precio referencial y distrito', () => {
    const mockDest: DestinationListItem = {
      id: '11111111-1111-1111-1111-111111111111',
      slug: 'santuario-nacional-ampay',
      nombre: 'Santuario Nacional de Ampay',
      distrito: 'Tamburco',
      provincia: 'Abancay',
      categoria: 'naturaleza',
      descripcion_corta: 'Bosque nativo de intimpa.',
      nivel_presupuesto: 'bajo',
      precio_referencial_min: 15,
      precio_referencial_max: 45,
      es_precio_referencial: true,
      duracion_sugerida_horas: 4,
      imagen_url: '/uploads/seed/santuario-nacional-ampay.webp',
      fuente: 'SERNANP',
      ultima_actualizacion: '2026-11-20T10:00:00Z',
      es_dato_de_prueba: true,
      etiquetas: ['naturaleza'],
    };

    renderWithProviders(<DestinationCard destination={mockDest} />);
    expect(screen.getByText('Santuario Nacional de Ampay')).toBeInTheDocument();
    expect(screen.getByText('Tamburco, Abancay')).toBeInTheDocument();
    expect(screen.getByText('Dato de prueba')).toBeInTheDocument();
    expect(screen.getByText('Precio referencial')).toBeInTheDocument();
    expect(screen.getByText(/Tarifa referencial: S\/ 15 - S\/ 45/)).toBeInTheDocument();
  });
});

describe('LoginPage', () => {
  it('valida campos vacíos y rellena credenciales demo con un clic', async () => {
    const user = userEvent.setup();
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      new Response(JSON.stringify({ error: { code: 'UNAUTHORIZED', message: 'Error' } }), {
        status: 401,
      }),
    );

    renderWithProviders(<LoginPage />);

    await user.click(screen.getByRole('button', { name: 'Ingresar' }));
    expect(await screen.findByText('Ingresa un correo electrónico válido.')).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Demo Visitante' }));
    expect(screen.getByLabelText('Correo electrónico')).toHaveValue('visitante@rutasvivas.pe');
    vi.restoreAllMocks();
  });
});
