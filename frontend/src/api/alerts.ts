import client from "./client";

export interface AlertRule {
  id: number;
  station_id: number;
  alert_type: string;
  alert_level: string;
  threshold_value: number;
  comparison: string;
  message_template: string;
  is_active: boolean;
  created_at: string;
}

export interface Alert {
  id: number;
  station_id: number;
  forecast_id: number | null;
  alert_level: string;
  alert_type: string;
  threshold_value: number;
  actual_value: number;
  message: string;
  is_resolved: boolean;
  created_at: string;
  resolved_at: string | null;
}

export function listAlertRules(params?: Record<string, any>) {
  return client.get<AlertRule[]>("/alerts/rules", { params });
}

export function createAlertRule(data: Partial<AlertRule>) {
  return client.post<AlertRule>("/alerts/rules", data);
}

export function deleteAlertRule(id: number) {
  return client.delete(`/alerts/rules/${id}`);
}

export function listAlerts(params?: Record<string, any>) {
  return client.get<Alert[]>("/alerts", { params });
}

export function resolveAlert(id: number) {
  return client.put(`/alerts/${id}/resolve`);
}
