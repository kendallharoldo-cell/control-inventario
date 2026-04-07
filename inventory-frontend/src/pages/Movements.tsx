import { useEffect, useState } from "react";
import { api, Movement, MovementInput, Product } from "../lib/api";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Textarea } from "@/components/ui/textarea";
import {
  Table, TableBody, TableCell, TableHead, TableHeader, TableRow,
} from "@/components/ui/table";
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter,
} from "@/components/ui/dialog";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { ArrowLeftRight, ArrowDown, ArrowUp } from "lucide-react";

export function Movements() {
  const [movements, setMovements] = useState<Movement[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [error, setError] = useState("");
  const [filterType, setFilterType] = useState<string>("all");
  const [form, setForm] = useState<MovementInput>({
    product_id: 0, movement_type: "entrada", quantity: 1, notes: "",
  });

  const loadData = () => {
    const params = filterType !== "all" ? { movement_type: filterType } : undefined;
    api.getMovements(params).then(setMovements);
    api.getProducts().then(setProducts);
  };

  useEffect(() => { loadData(); }, [filterType]);

  const openCreate = (type: string) => {
    setForm({ product_id: 0, movement_type: type, quantity: 1, notes: "" });
    setError("");
    setDialogOpen(true);
  };

  const handleSave = async () => {
    if (!form.product_id) { setError("Seleccione un producto"); return; }
    try {
      await api.createMovement(form);
      setDialogOpen(false);
      loadData();
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Error");
    }
  };

  const formatDate = (d: string | null) => {
    if (!d) return "—";
    return new Date(d).toLocaleString("es");
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-zinc-800 flex items-center gap-2">
          <ArrowLeftRight className="h-6 w-6" /> Movimientos de Stock
        </h2>
        <div className="flex gap-2">
          <Button onClick={() => openCreate("entrada")} className="bg-green-600 hover:bg-green-700">
            <ArrowDown className="h-4 w-4 mr-2" /> Entrada
          </Button>
          <Button onClick={() => openCreate("salida")} variant="destructive">
            <ArrowUp className="h-4 w-4 mr-2" /> Salida
          </Button>
        </div>
      </div>

      <Card className="mb-6">
        <CardContent className="p-4">
          <div className="flex items-center gap-4">
            <Label>Filtrar por tipo:</Label>
            <Select value={filterType} onValueChange={setFilterType}>
              <SelectTrigger className="w-48">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">Todos</SelectItem>
                <SelectItem value="entrada">Entradas</SelectItem>
                <SelectItem value="salida">Salidas</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Fecha</TableHead>
                <TableHead>Producto</TableHead>
                <TableHead>Tipo</TableHead>
                <TableHead className="text-right">Cantidad</TableHead>
                <TableHead>Notas</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {movements.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={5} className="text-center text-zinc-500 py-8">
                    No hay movimientos registrados
                  </TableCell>
                </TableRow>
              ) : (
                movements.map((m) => (
                  <TableRow key={m.id}>
                    <TableCell className="text-zinc-500 text-sm">{formatDate(m.created_at)}</TableCell>
                    <TableCell className="font-medium">{m.product_name}</TableCell>
                    <TableCell>
                      <Badge variant={m.movement_type === "entrada" ? "default" : "destructive"}>
                        {m.movement_type === "entrada" ? "Entrada" : "Salida"}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-right font-mono">
                      {m.movement_type === "entrada" ? "+" : "-"}{m.quantity}
                    </TableCell>
                    <TableCell className="text-zinc-500">{m.notes || "—"}</TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>
              {form.movement_type === "entrada" ? "Registrar Entrada" : "Registrar Salida"}
            </DialogTitle>
          </DialogHeader>
          {error && <p className="text-sm text-red-500">{error}</p>}
          <div className="grid gap-4">
            <div>
              <Label>Producto</Label>
              <Select
                value={form.product_id ? String(form.product_id) : ""}
                onValueChange={(v) => setForm({ ...form, product_id: parseInt(v) })}
              >
                <SelectTrigger><SelectValue placeholder="Seleccionar producto" /></SelectTrigger>
                <SelectContent>
                  {products.map((p) => (
                    <SelectItem key={p.id} value={String(p.id)}>
                      {p.name} (Stock: {p.stock})
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div>
              <Label>Cantidad</Label>
              <Input
                type="number"
                min="1"
                value={form.quantity}
                onChange={(e) => setForm({ ...form, quantity: parseInt(e.target.value) || 1 })}
              />
            </div>
            <div>
              <Label>Notas</Label>
              <Textarea
                value={form.notes}
                onChange={(e) => setForm({ ...form, notes: e.target.value })}
                placeholder="Notas opcionales..."
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="secondary" onClick={() => setDialogOpen(false)}>Cancelar</Button>
            <Button
              onClick={handleSave}
              className={form.movement_type === "entrada" ? "bg-green-600 hover:bg-green-700" : ""}
              variant={form.movement_type === "salida" ? "destructive" : "default"}
            >
              Registrar
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
