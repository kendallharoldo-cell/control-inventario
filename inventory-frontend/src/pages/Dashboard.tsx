import { useEffect, useState } from "react";
import { api, DashboardStats, LowStockProduct, RecentMovement } from "../lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Package, Tag, Truck, DollarSign, AlertTriangle, ArrowLeftRight } from "lucide-react";

export function Dashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [lowStock, setLowStock] = useState<LowStockProduct[]>([]);
  const [recentMovements, setRecentMovements] = useState<RecentMovement[]>([]);

  useEffect(() => {
    api.getStats().then(setStats);
    api.getLowStock().then(setLowStock);
    api.getRecentMovements().then(setRecentMovements);
  }, []);

  const statCards = stats
    ? [
        { title: "Productos", value: stats.total_products, icon: Package, color: "text-blue-500" },
        { title: "Categorías", value: stats.total_categories, icon: Tag, color: "text-green-500" },
        { title: "Proveedores", value: stats.total_suppliers, icon: Truck, color: "text-purple-500" },
        {
          title: "Valor del Inventario",
          value: `Q${stats.total_stock_value.toLocaleString("es", { minimumFractionDigits: 2 })}`,
          icon: DollarSign,
          color: "text-yellow-500",
        },
        { title: "Stock Bajo", value: stats.low_stock_count, icon: AlertTriangle, color: "text-red-500" },
        { title: "Movimientos Hoy", value: stats.total_movements_today, icon: ArrowLeftRight, color: "text-cyan-500" },
      ]
    : [];

  return (
    <div>
      <h2 className="text-2xl font-bold text-zinc-800 mb-6">Dashboard</h2>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
        {statCards.map((card) => (
          <Card key={card.title}>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-zinc-500">{card.title}</p>
                  <p className="text-2xl font-bold mt-1">{card.value}</p>
                </div>
                <card.icon className={`h-8 w-8 ${card.color}`} />
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <AlertTriangle className="h-5 w-5 text-red-500" />
              Productos con Stock Bajo
            </CardTitle>
          </CardHeader>
          <CardContent>
            {lowStock.length === 0 ? (
              <p className="text-sm text-zinc-500">No hay productos con stock bajo</p>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Producto</TableHead>
                    <TableHead>SKU</TableHead>
                    <TableHead className="text-right">Stock</TableHead>
                    <TableHead className="text-right">Mínimo</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {lowStock.map((p) => (
                    <TableRow key={p.id}>
                      <TableCell className="font-medium">{p.name}</TableCell>
                      <TableCell className="text-zinc-500">{p.sku}</TableCell>
                      <TableCell className="text-right">
                        <Badge variant={p.stock === 0 ? "destructive" : "secondary"}>
                          {p.stock}
                        </Badge>
                      </TableCell>
                      <TableCell className="text-right">{p.min_stock}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <ArrowLeftRight className="h-5 w-5 text-cyan-500" />
              Movimientos Recientes
            </CardTitle>
          </CardHeader>
          <CardContent>
            {recentMovements.length === 0 ? (
              <p className="text-sm text-zinc-500">No hay movimientos recientes</p>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Producto</TableHead>
                    <TableHead>Tipo</TableHead>
                    <TableHead className="text-right">Cantidad</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {recentMovements.map((m) => (
                    <TableRow key={m.id}>
                      <TableCell className="font-medium">{m.product_name}</TableCell>
                      <TableCell>
                        <Badge variant={m.movement_type === "entrada" ? "default" : "destructive"}>
                          {m.movement_type === "entrada" ? "Entrada" : "Salida"}
                        </Badge>
                      </TableCell>
                      <TableCell className="text-right">{m.quantity}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
