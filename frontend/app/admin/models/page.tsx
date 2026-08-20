"use client";
import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { assetUrl, createModel, deleteModel, listModels, updateModel, type ModelOut } from "@/lib/api";
import EditAssetForm from "@/components/edit-asset-form";

export default function ModelsPage() {
  const [models, setModels] = useState<ModelOut[]>([]);
  const [error, setError] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [tags, setTags] = useState("");
  const [uploading, setUploading] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    setModels(await listModels());
  }, []);

  useEffect(() => {
    refresh().catch((e) => setError(String(e)));
  }, [refresh]);

  async function onSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!file) return;
    setUploading(true);
    setError("");
    try {
      await createModel(
        file,
        name,
        description,
        tags.split(",").map((t) => t.trim()).filter(Boolean)
      );
      setFile(null);
      setName("");
      setDescription("");
      setTags("");
      await refresh();
    } catch (err) {
      setError(String(err));
    } finally {
      setUploading(false);
    }
  }

  async function onDelete(id: string) {
    if (!window.confirm("Delete this model and its stored file?")) return;
    try {
      await deleteModel(id);
      await refresh();
    } catch (err) {
      setError(String(err));
    }
  }

  return (
    <div>
      <h1>Models</h1>
      {error && <p className="error">{error}</p>}
      <form className="upload-form" onSubmit={onSubmit}>
        <input type="file" accept=".glb" required onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
        <input placeholder="Name" required value={name} onChange={(e) => setName(e.target.value)} />
        <input placeholder="Description" value={description} onChange={(e) => setDescription(e.target.value)} />
        <input placeholder="Tags (comma separated)" value={tags} onChange={(e) => setTags(e.target.value)} />
        <button type="submit" disabled={uploading}>{uploading ? "Uploading..." : "Upload GLB"}</button>
      </form>
      <ul className="list">
        {models.map((m) => (
          <li key={m.id}>
            {editingId === m.id ? (
              <EditAssetForm
                initial={{ name: m.name, description: m.description, tags: m.tags }}
                onCancel={() => setEditingId(null)}
                onSave={async (n, d, t) => {
                  await updateModel(m.id, { name: n, description: d, tags: t });
                  setEditingId(null);
                  await refresh();
                }}
              />
            ) : (
              <>
                <strong>{m.name}</strong>
                <span>{m.original_filename}</span>
                <span>{m.tags.join(", ")}</span>
                <a href={assetUrl(m.asset_url)} target="_blank" rel="noreferrer">File</a>
                <button onClick={() => setEditingId(m.id)}>Edit</button>
                <button onClick={() => onDelete(m.id)}>Delete</button>
              </>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}