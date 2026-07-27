import client from "./client";

export interface Station {
  id: number;
  code: string;
  name: string;
  type: string;
  river: string | null;
  basin: string | null;
  longitude: number;
  latitude: number;
  elevation: number | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export function listStations(params?: Record<string, any>) {
  return client.get<Station[]>("/stations", { params });
}

export function getStation(id: number) {
  return client.get<Station>(`/stations/${id}`);
}

export function createStation(data: Partial<Station>) {
  return client.post<Station>("/stations", data);
}

export function updateStation(id: number, data: Partial<Station>) {
  return client.put<Station>(`/stations/${id}`, data);
}

export function deleteStation(id: number) {
  return client.delete(`/stations/${id}`);
}
