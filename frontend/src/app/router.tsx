import { Link, Route, Routes } from 'react-router-dom';
import { ProtectedRoute } from '../components/layout/ProtectedRoute';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { ChatAssistantPage } from '../features/assistant/ChatAssistantPage';
import { LoginPage } from '../features/auth/LoginPage';
import { RegisterPage } from '../features/auth/RegisterPage';
import { DestinationDetailPage } from '../features/destinations/DestinationDetailPage';
import { ExplorerPage } from '../features/destinations/ExplorerPage';
import { HomePage } from '../features/destinations/HomePage';
import { FavoritesPage } from '../features/favorites/FavoritesPage';
import { ItineraryDetailPage } from '../features/itinerary/ItineraryDetailPage';
import { PlannerPage } from '../features/itinerary/PlannerPage';
import { ProviderPanelPage } from '../features/provider-panel/ProviderPanelPage';

export function AppRouter() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/explorar" element={<ExplorerPage />} />
      <Route path="/destinos/:id" element={<DestinationDetailPage />} />
      <Route path="/planificador" element={<PlannerPage />} />
      <Route path="/asistente" element={<ChatAssistantPage />} />
      <Route
        path="/favoritos"
        element={
          <ProtectedRoute>
            <FavoritesPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/itinerarios/:id"
        element={
          <ProtectedRoute>
            <ItineraryDetailPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/panel-prestador"
        element={
          <ProtectedRoute allowedRoles={['prestador', 'admin']}>
            <ProviderPanelPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="*"
        element={
          <main className="mx-auto max-w-xl px-4 py-16">
            <Card className="p-8 text-center">
              <p className="text-sm font-bold uppercase tracking-wide text-terracota-600">
                Error 404
              </p>
              <h1 className="mt-2 text-2xl font-extrabold text-piedra-900">
                No encontramos esta página
              </h1>
              <p className="mt-2 text-sm text-piedra-800/80">
                La ruta que buscas no existe o fue movida. Vuelve al inicio o explora el catálogo
                de Apurímac.
              </p>
              <div className="mt-6 flex flex-wrap justify-center gap-3">
                <Link to="/">
                  <Button>Ir al inicio</Button>
                </Link>
                <Link to="/explorar">
                  <Button variant="outline">Explorar destinos</Button>
                </Link>
              </div>
            </Card>
          </main>
        }
      />
    </Routes>
  );
}
