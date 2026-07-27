import client from "./client";

export interface ObservationRecord {
  id: number;
  station_id: number;
  time: string;
  value: number;
  quality?: string;
  interval?: string;
  created_at: string;
}

export function listWaterLevels(params: Record<string, any>) {
  return client.get<ObservationRecord[]>("/observations/water-level", { params });
}

export function listDischarges(params: Record<string, any>) {
  return client.get<ObservationRecord[]>("/observations/discharge", { params });
}

export function listRainfalls(params: Record<string, any>) {
  return client.get<ObservationRecord[]>("/observations/rainfall", { params });
}

export function importCSV(formData: FormData, params: Record<string, any>) {
  return client.post("/observations/import", formData, {
    params,
    headers: { "Content-Type": "multipart/form-data" },
  });
}

export function getQualityReport(stationId: number) {
  return client.get("/observations/quality-report", { params: { station_id: stationId } });
}
