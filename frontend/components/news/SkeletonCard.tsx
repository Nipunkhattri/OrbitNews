export default function SkeletonCard({ variant = "default" }: { variant?: "default" | "horizontal" }) {
  if (variant === "horizontal") {
    return (
      <div className="flex gap-4 animate-pulse">
        <div className="w-32 h-24 sm:w-40 sm:h-28 rounded-lg skeleton shrink-0" />
        <div className="flex flex-col justify-center gap-2 flex-1">
          <div className="skeleton h-3 w-16" />
          <div className="skeleton h-4 w-full" />
          <div className="skeleton h-4 w-3/4" />
          <div className="skeleton h-3 w-20" />
        </div>
      </div>
    );
  }

  return (
    <div
      className="rounded-xl overflow-hidden"
      style={{ backgroundColor: "var(--bg-secondary)", boxShadow: "var(--card-shadow)" }}
    >
      <div className="w-full aspect-[16/10] skeleton" />
      <div className="p-4 sm:p-5 space-y-3">
        <div className="skeleton h-3 w-16" />
        <div className="skeleton h-5 w-full" />
        <div className="skeleton h-5 w-4/5" />
        <div className="skeleton h-3 w-full" />
        <div className="skeleton h-3 w-2/3" />
        <div className="flex justify-between pt-3 border-t" style={{ borderColor: "var(--border)" }}>
          <div className="skeleton h-3 w-24" />
          <div className="skeleton h-3 w-16" />
        </div>
      </div>
    </div>
  );
}
