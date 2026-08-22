"use client";
import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { createProduct, listMaterials, listModels, listProducts, saveBinding, type MaterialOut, type ModelOut, type ProductOut } from "@/lib/api";

function BindingEditor({
  product,
  models,
  materials,
  onClose,
  onSaved,
}: {
  product: ProductOut;
  models: ModelOut[];
  materials: MaterialOut[];
  onClose: () => void;
  onSaved: () => Promise<void>;
}) {
  const [modelId, setModelId] = useState(product.binding?.model_id ?? "");
  const [ordered, setOrdered] = useState<string[]>(product.binding?.material_ids ?? []);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  function toggleMaterial(id: string) {
    setOrdered((prev) => (prev.includes(id) ? prev.filter((m) => m !== id) : [...prev, id]));
  }

  function moveMaterial(id: string, dir: -1 | 1) {
    setOrdered((prev) => {
      const i = prev.indexOf(id);
      const j = i + dir;
      if (i < 0 || j < 0 || j >= prev.length) return prev;
      const next = [...prev];
      [next[i], next[j]] = [next[j], next[i]];
      return next;
    });
  }

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      await saveBinding(product.id, modelId, ordered);
      await onSaved();
      onClose();
    } catch (err) {
      setError(String(err));
    } finally {
      setSaving(false);
    }
  }

  return (
    <form className="binding-form" onSubmit={submit}>
      <select value={modelId} onChange={(e) => setModelId(e.target.value)} required>
        <option value="" disabled>Select model</option>
        {models.map((m) => (
          <option key={m.id} value={m.id}>{m.name}</option>
        ))}
      </select>
      <ul className="materials">
        {materials.map((mat) => {
          const selected = ordered.includes(mat.id);
          const index = ordered.indexOf(mat.id);
          return (
            <li key={mat.id}>
              <label>
                <input type="checkbox" checked={selected} onChange={() => toggleMaterial(mat.id)} />
                {mat.name}
              </label>
              {selected && (
                <>
                  <button type="button" onClick={() => moveMaterial(mat.id, -1)} disabled={index === 0}>▲</button>
                  <button type="button" onClick={() => moveMaterial(mat.id, 1)} disabled={index === ordered.length - 1}>▼</button>
                </>
              )}
            </li>
          );
        })}
      </ul>
      <button type="submit" disabled={saving}>{saving ? "Saving..." : "Save binding"}</button>
      <button type="button" onClick={onClose}>Cancel</button>
      {error && <span className="error">{error}</span>}
    </form>
  );
}

export default function ProductsPage() {
  const [products, setProducts] = useState<ProductOut[]>([]);
  const [models, setModels] = useState<ModelOut[]>([]);
  const [materials, setMaterials] = useState<MaterialOut[]>([]);
  const [error, setError] = useState("");
  const [newName, setNewName] = useState("");
  const [editingId, setEditingId] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    const [p, m, mat] = await Promise.all([listProducts(), listModels(), listMaterials()]);
    setProducts(p);
    setModels(m);
    setMaterials(mat);
  }, []);

  useEffect(() => {
    refresh().catch((e) => setError(String(e)));
  }, [refresh]);

  async function onCreate(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setError("");
    try {
      await createProduct(newName);
      setNewName("");
      await refresh();
    } catch (err) {
      setError(String(err));
    }
  }

  const modelName = (id: string) => models.find((m) => m.id === id)?.name ?? id;

  return (
    <div>
      <h1>Products</h1>
      {error && <p className="error">{error}</p>}
      <form className="upload-form" onSubmit={onCreate}>
        <input placeholder="New product name" required value={newName} onChange={(e) => setNewName(e.target.value)} />
        <button type="submit">Create product</button>
      </form>
      <ul className="list">
        {products.map((p) => (
          <li key={p.id}>
            {editingId === p.id ? (
              <BindingEditor
                product={p}
                models={models}
                materials={materials}
                onClose={() => setEditingId(null)}
                onSaved={refresh}
              />
            ) : (
              <>
                <strong>{p.name}</strong>
                <span>
                  {p.binding
                    ? `Bound: ${modelName(p.binding.model_id)} · ${p.binding.material_ids.length} material(s)`
                    : "Not bound"}
                </span>
                <button onClick={() => setEditingId(p.id)}>{p.binding ? "Edit binding" : "Set binding"}</button>
              </>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}