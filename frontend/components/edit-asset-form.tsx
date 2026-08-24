"use client";
import { useState } from "react";
import type { FormEvent } from "react";

export default function EditAssetForm({
  initial,
  onSave,
  onCancel,
}: {
  initial: { name: string; description: string; tags: string[] };
  onSave: (name: string, description: string, tags: string[]) => Promise<void>;
  onCancel: () => void;
}) {
  const [name, setName] = useState(initial.name);
  const [description, setDescription] = useState(initial.description);
  const [tags, setTags] = useState(initial.tags.join(", "));
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      await onSave(
        name,
        description,
        tags.split(",").map((t) => t.trim()).filter(Boolean)
      );
    } catch (err) {
      setError(String(err));
      setSaving(false);
    }
  }

  return (
    <form className="upload-form" onSubmit={submit}>
      <input value={name} onChange={(e) => setName(e.target.value)} required placeholder="Name" />
      <input value={description} onChange={(e) => setDescription(e.target.value)} placeholder="Description" />
      <input value={tags} onChange={(e) => setTags(e.target.value)} placeholder="Tags (comma separated)" />
      <button type="submit" disabled={saving}>{saving ? "Saving..." : "Save"}</button>
      <button type="button" onClick={onCancel}>Cancel</button>
      {error && <span className="error">{error}</span>}
    </form>
  );
}