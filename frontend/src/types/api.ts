export type Sentiment = 'positive' | 'negative' | 'neutral'

export interface DatasetSummary {
  id: string
  filename: string
  uploaded_at: string
  original_record_count: number
  processed_record_count: number
}

export interface SentimentCount {
  positive: number
  negative: number
  neutral: number
}

export interface SentimentChartRow {
  sentiment: Sentiment
  count: number
  percentage: number
}

export interface QualityAnalytics {
  available: boolean
  total_scored_reviews: number
  average_score: number | null
  category_counts: Record<'Low' | 'Medium' | 'High', number>
  dimension_averages: Record<string, number>
}

export interface AttributeChartRow {
  attribute: string
  total_mentions: number
  counts: SentimentCount
  percentages: SentimentCount
}

export interface CategoryChartRow {
  category: string
  total_reviews: number
  counts: SentimentCount
  percentages: SentimentCount
}

export interface ComplaintChartRow {
  complaint: string
  attributes: string[]
  count: number
  percentage: number
}

export interface TrendChartRow {
  date: string
  total_reviews: number
  counts: SentimentCount
  percentages: SentimentCount
  positive_percentage: number
}

export interface AnalyticsReport {
  sentiment?: {
    total_reviews: number
    counts: SentimentCount
    percentages: SentimentCount
    chart_data: SentimentChartRow[]
  }
  attribute_sentiment?: { chart_data: AttributeChartRow[] }
  quality?: QualityAnalytics
  categories?: {
    available: boolean
    category_column: string | null
    chart_data: CategoryChartRow[]
  }
  common_complaints?: {
    total_complaints: number
    chart_data: ComplaintChartRow[]
  }
  trends?: {
    available: boolean
    date_column: string | null
    valid_dates: number
    invalid_dates: number
    chart_data: TrendChartRow[]
  }
}

export interface DatasetReviewsResponse {
  dataset_id: string
  total_reviews: number
  limit: number
  offset: number
  reviews: ReviewSummary[]
}

export interface ReviewSummary {
  id: string
  reviewer_id: string | null
  category: string | null
  feedback: string
  review_sentiment: Sentiment
}

export interface ReviewAttribute {
  name: string
  source: string
  matched_keywords: string[] | null
  similarity: number | null
}

export interface ReviewSentiment {
  attribute_name: string
  sentiment: Sentiment
  score: number
  evidence: string
}

export interface QualityDimension {
  score: number
  explanation: string
}

export interface ReviewDetail {
  id: string
  dataset_id: string
  reviewer_id: string | null
  feedback: string
  cleaned_feedback: string
  category: string | null
  review_date: string | null
  rating: string | number | null
  review_sentiment: Sentiment
  semantic_cluster: number | null
  semantic_attributes: Record<string, number>
  source_data: Record<string, unknown>
  attributes: ReviewAttribute[]
  sentiment_results: ReviewSentiment[]
  quality_score: {
    overall_score: number
    category: 'Low' | 'Medium' | 'High'
    dimensions: Record<string, QualityDimension>
  } | null
}

export interface UploadResponse {
  message: string
  dataset_id: string
  filename: string
  original_records: number
  processed_records: number
  removed_records: number
  columns: string[]
  preview: Array<Record<string, unknown>>
  analytics: AnalyticsReport
}

export interface MatchComponent {
  score: number
  explanation: string
}

export interface ReviewerMatch {
  reviewer_id: string
  match_score: number
  rank: number
  components: Record<string, MatchComponent>
}

export interface MatchingResponse {
  match_run_id: string
  requirements: {
    garment_category: string
    required_fit: string
    fabric: string
  }
  reviewer_count: number
  matches: ReviewerMatch[]
}
