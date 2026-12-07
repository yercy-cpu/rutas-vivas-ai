import { ShieldCheck } from 'lucide-react';
import { Link } from 'react-router-dom';

export function Footer() {
  return (
    <footer className="mt-16 border-t border-piedra-200 bg-white">
      <div className="mx-auto flex max-w-7xl flex-col gap-6 px-4 py-10 sm:px-6 md:flex-row md:items-center md:justify-between lg:px-8">
        <div>
          <p className="text-base font-extrabold text-piedra-900">RUTAS VIVAS AI</p>
          <p className="text-sm text-piedra-800/80">
            &ldquo;Descubre Apurímac, vive cada historia&rdquo; · MVP SLAY HACKS 2026
          </p>
        </div>

        <div className="flex items-start gap-2 rounded-xl border border-piedra-200 bg-piedra-50 px-4 py-3 text-xs text-piedra-800 md:max-w-md">
          <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-ampay-700" aria-hidden="true" />
          <p>
            Transparencia: los precios son referenciales, la IA orienta sobre el catálogo real y{' '}
            <strong>nunca</strong> confirma reservas ni procesa pagos.
          </p>
        </div>

        <div className="flex flex-wrap gap-4 text-sm font-medium text-ampay-700">
          <Link to="/explorar" className="hover:underline">
            Explorar
          </Link>
          <Link to="/planificador" className="hover:underline">
            Planificador
          </Link>
          <Link to="/asistente" className="hover:underline">
            RUTAS AI
          </Link>
        </div>
      </div>
    </footer>
  );
}
