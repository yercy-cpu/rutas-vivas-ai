import { Footer } from '../components/layout/Footer';
import { Navbar } from '../components/layout/Navbar';
import { AppProviders } from './providers';
import { AppRouter } from './router';

export function App() {
  return (
    <AppProviders>
      <div className="flex min-h-screen flex-col bg-piedra-50 text-piedra-900">
        <Navbar />
        <div className="flex-1">
          <AppRouter />
        </div>
        <Footer />
      </div>
    </AppProviders>
  );
}
export default App;
