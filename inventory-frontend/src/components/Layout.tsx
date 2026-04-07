import { Link, useLocation } from "react-router-dom";
import { LayoutDashboard, Package, Tag, Truck, ArrowLeftRight, Users, LogOut } from "lucide-react";
import { useAuth } from "../lib/auth";

const navItems = [
  { path: "/", label: "Dashboard", icon: LayoutDashboard },
  { path: "/products", label: "Productos", icon: Package },
  { path: "/categories", label: "Categorías", icon: Tag },
  { path: "/suppliers", label: "Proveedores", icon: Truck },
  { path: "/movements", label: "Movimientos", icon: ArrowLeftRight },
];

export function Layout({ children }: { children: React.ReactNode }) {
  const location = useLocation();
  const { user, logout } = useAuth();

  const allNavItems = user?.is_admin
    ? [...navItems, { path: "/users", label: "Usuarios", icon: Users }]
    : navItems;

  return (
    <div className="flex h-screen bg-zinc-50">
      <aside className="w-64 bg-zinc-900 text-white flex flex-col">
        <div className="p-6 border-b border-zinc-700">
          <h1 className="text-xl font-bold flex items-center gap-2">
            <Package className="h-6 w-6 text-blue-400" />
            Inventario
          </h1>
          <p className="text-xs text-zinc-400 mt-1">Control de Stock</p>
        </div>
        <nav className="flex-1 p-4 space-y-1">
          {allNavItems.map((item) => {
            const isActive = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-blue-600 text-white"
                    : "text-zinc-300 hover:bg-zinc-800 hover:text-white"
                }`}
              >
                <item.icon className="h-4 w-4" />
                {item.label}
              </Link>
            );
          })}
        </nav>
        <div className="p-4 border-t border-zinc-700 space-y-3">
          {user && (
            <div className="text-xs text-zinc-400 text-center">
              {user.full_name}
              {user.is_admin && <span className="ml-1 text-blue-400">(Admin)</span>}
            </div>
          )}
          <button
            onClick={logout}
            className="flex items-center gap-2 w-full px-3 py-2 rounded-lg text-sm text-zinc-300 hover:bg-zinc-800 hover:text-white transition-colors"
          >
            <LogOut className="h-4 w-4" />
            Cerrar Sesión
          </button>
        </div>
      </aside>
      <main className="flex-1 overflow-auto">
        <div className="p-8">{children}</div>
      </main>
    </div>
  );
}
