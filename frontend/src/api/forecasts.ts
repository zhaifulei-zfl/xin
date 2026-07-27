import client from "./client";

export interface ForecastResult {
  id: number;
  station_id: number;
  model_name: string;
  forecast_time: string;
  target_time: string;
  lead_time: number;
  predicted_value: number;
  predicted_type: string;
  confidence_lower: number | null;
  confidence_upper: number | null;
  created_at: string;
}

export interface ModelInfo {
  name: string;
  display_name: string;
  description: string;
}

export function listModels() {
  return client.get<ModelInfo[]>("/forecasts/models");
}

export function runForecast(data: { station_id: number; model_name: string; lead_time: number }) {
  return client.post<ForecastResult[]>("/forecasts/run", data);
}

export function listForecasts(params: Record<string, any>) {
  return client.get<ForecastResult[]>("/forecasts", { params });
}

export function getForecastCompare(params: Record<string, any>) {
  return client.get("/forecasts/data/compare", { params });
}
