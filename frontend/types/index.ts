export interface Category {
  id: number;
  name: string;
  slug: string;
  trending_score: number;
}

export interface NewsArticle {
  id: number;
  title: string;
  summary: string;
  image_url: string | null;
  category: Category | null;
  like_count: number;
  view_count: number;
  created_at: string;

}

export interface NewsDetail extends NewsArticle {
  sources: string[] | null;
  ai_metadata?: Record<string, unknown> | null;
}

export interface NewsFeedResponse {
  items: NewsArticle[];
  total: number;
  page: number;
  limit: number;
  has_more: boolean;
}
