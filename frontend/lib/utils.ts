import { formatDistanceToNow, format } from "date-fns";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export function resolveImageUrl(url: string | null | undefined): string {
  if (!url) return "/placeholder-news.svg";
  if (url.startsWith("http")) return url;
  return `${API_BASE}${url.startsWith("/") ? "" : "/"}${url}`;
}

export function timeAgo(dateString: string): string {
  try {
    return formatDistanceToNow(new Date(dateString), { addSuffix: true });
  } catch {
    return "";
  }
}

export function formatDate(dateString: string): string {
  try {
    return format(new Date(dateString), "MMMM d, yyyy");
  } catch {
    return "";
  }
}

export function formatDateShort(dateString: string): string {
  try {
    return format(new Date(dateString), "MMM d, yyyy");
  } catch {
    return "";
  }
}

export function truncate(str: string, maxLength: number): string {
  if (str.length <= maxLength) return str;
  return str.slice(0, maxLength).trimEnd() + "…";
}

export function getCategoryColor(slug: string): string {
  const colors: Record<string, string> = {
    world: "#1d4ed8",
    technology: "#7c3aed",
    tech: "#7c3aed",
    finance: "#059669",
    business: "#059669",
    sports: "#dc2626",
    entertainment: "#d97706",
    health: "#0891b2",
    science: "#4f46e5",
    politics: "#be123c",
    lifestyle: "#db2777",
    opinion: "#9333ea",
    environment: "#16a34a",
    education: "#2563eb",
  };
  return colors[slug.toLowerCase()] || "#6b7280";
}
