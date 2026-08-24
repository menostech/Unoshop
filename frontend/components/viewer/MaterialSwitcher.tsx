"use client";

export type MaterialOption = { id: string; name: string };

export default function MaterialSwitcher({
  materials,
  selectedId,
  onSelect,
}: {
  materials: MaterialOption[];
  selectedId: string | null;
  onSelect: (id: string) => void;
}) {
  if (materials.length === 0) return null;

  return (
    <div className="material-switcher" role="radiogroup" aria-label="Material">
      {materials.map((m) => {
        const active = selectedId === m.id;
        return (
          <button
            key={m.id}
            type="button"
            role="radio"
            aria-checked={active}
            className={active ? "material-option active" : "material-option"}
            onClick={() => onSelect(m.id)}
          >
            {m.name}
          </button>
        );
      })}
    </div>
  );
}
