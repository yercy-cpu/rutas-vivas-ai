import { Route, Routes } from 'react-router-dom';
import { ProtectedRoute } from '../components/layout/ProtectedRoute';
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
    </Routes>
  );
}
