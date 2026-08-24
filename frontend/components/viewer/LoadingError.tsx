export type LoadingErrorVariant = "error" | "empty";

export default function LoadingError({
  variant,
  message,
}: {
  variant: LoadingErrorVariant;
  message: string;
}) {
  const role = variant === "error" ? "alert" : "status";
  const className = variant === "error" ? "viewer-panel viewer-error" : "viewer-panel viewer-empty";
  return (
    <div className={className} role={role}>
      {variant === "error" ? "⚠ " : ""}
      {message}
    </div>
  );
}
