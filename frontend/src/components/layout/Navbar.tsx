import { Compass, Heart, LogOut, Menu, Mountain, Sparkles, Store, X } from 'lucide-react';
import { useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../../features/auth/auth-context';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';

export function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = useState(false);

  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    `inline-flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
      isActive
        ? 'bg-ampay-50 text-ampay-800'
        : 'text-piedra-800 hover:bg-piedra-100 hover:text-piedra-900'
    }`;

  const handleLogout = () => {
    logout();
    setMenuOpen(false);
    navigate('/');
  };

  return (
    <header className="sticky top-0 z-40 border-b border-piedra-200 bg-white/95 backdrop-blur">
      <nav
        aria-label="Navegación principal"
        className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6 lg:px-8"
      >
        <Link to="/" className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-ampay-700 text-white shadow-sm">
            <Mountain className="h-5 w-5" aria-hidden="true" />
          </div>
          <div>
            <span className="block text-base font-extrabold tracking-tight text-piedra-900">
              RUTAS VIVAS <span className="text-terracota-600">AI</span>
            </span>
            <span className="block text-[11px] font-medium text-piedra-800/75">
              Apurímac, Perú
            </span>
          </div>
        </Link>

        <div className="hidden items-center gap-1 md:flex">
          <NavLink to="/explorar" className={navLinkClass}>
            <Compass className="h-4 w-4" aria-hidden="true" />
            Explorar
          </NavLink>
          <NavLink to="/planificador" className={navLinkClass}>
            Planificador
          </NavLink>
          <NavLink to="/asistente" className={navLinkClass}>
            <Sparkles className="h-4 w-4 text-terracota-600" aria-hidden="true" />
            RUTAS AI
          </NavLink>
          {user ? (
            <NavLink to="/favoritos" className={navLinkClass}>
              <Heart className="h-4 w-4" aria-hidden="true" />
              Guardados
            </NavLink>
          ) : null}
          {user && (user.rol === 'prestador' || user.rol === 'admin') ? (
            <NavLink to="/panel-prestador" className={navLinkClass}>
              <Store className="h-4 w-4" aria-hidden="true" />
              Panel Prestador
            </NavLink>
          ) : null}
        </div>

        <div className="hidden items-center gap-3 md:flex">
          {user ? (
            <>
              <div className="flex items-center gap-2">
                <span className="text-sm font-medium text-piedra-800">
                  {user.nombre_completo.split(' ')[0]}
                </span>
                <Badge variant="ampay">{user.rol}</Badge>
              </div>
              <Button variant="outline" size="sm" onClick={handleLogout}>
                <LogOut className="h-4 w-4" aria-hidden="true" />
                Salir
              </Button>
            </>
          ) : (
            <>
              <Link to="/login">
                <Button variant="ghost" size="sm">
                  Ingresar
                </Button>
              </Link>
              <Link to="/register">
                <Button variant="primary" size="sm">
                  Crear cuenta
                </Button>
              </Link>
            </>
          )}
        </div>

        <button
          type="button"
          className="inline-flex items-center justify-center rounded-lg p-2 text-piedra-800 hover:bg-piedra-100 md:hidden"
          aria-expanded={menuOpen}
          aria-label={menuOpen ? 'Cerrar menú' : 'Abrir menú'}
          onClick={() => setMenuOpen((prev) => !prev)}
        >
          {menuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
        </button>
      </nav>

      {menuOpen ? (
        <div className="border-t border-piedra-200 bg-white px-4 py-4 md:hidden">
          <div className="flex flex-col gap-1">
            <NavLink to="/explorar" className={navLinkClass} onClick={() => setMenuOpen(false)}>
              Explorar destinos
            </NavLink>
            <NavLink
              to="/planificador"
              className={navLinkClass}
              onClick={() => setMenuOpen(false)}
            >
              Planificador por días
            </NavLink>
            <NavLink to="/asistente" className={navLinkClass} onClick={() => setMenuOpen(false)}>
              Chat RUTAS AI
            </NavLink>
            {user ? (
              <NavLink
                to="/favoritos"
                className={navLinkClass}
                onClick={() => setMenuOpen(false)}
              >
                Favoritos e Itinerarios
              </NavLink>
            ) : null}
            {user && (user.rol === 'prestador' || user.rol === 'admin') ? (
              <NavLink
                to="/panel-prestador"
                className={navLinkClass}
                onClick={() => setMenuOpen(false)}
              >
                Panel del Prestador
              </NavLink>
            ) : null}
          </div>
          <div className="mt-4 border-t border-piedra-200 pt-3">
            {user ? (
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-semibold text-piedra-900">{user.nombre_completo}</p>
                  <p className="text-xs text-piedra-800/75 capitalize">{user.rol}</p>
                </div>
                <Button variant="outline" size="sm" onClick={handleLogout}>
                  Salir
                </Button>
              </div>
            ) : (
              <div className="flex gap-2">
                <Link to="/login" className="flex-1" onClick={() => setMenuOpen(false)}>
                  <Button variant="outline" size="sm" className="w-full">
                    Ingresar
                  </Button>
                </Link>
                <Link to="/register" className="flex-1" onClick={() => setMenuOpen(false)}>
                  <Button variant="primary" size="sm" className="w-full">
                    Crear cuenta
                  </Button>
                </Link>
              </div>
            )}
          </div>
        </div>
      ) : null}
    </header>
  );
}
