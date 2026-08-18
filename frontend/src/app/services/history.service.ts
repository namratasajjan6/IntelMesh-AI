import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface SessionSummary {
  id: string;
  created_at: string;
  title: string;
  message_count: number;
}

export interface SessionMessage {
  role: string;
  content: string;
  timestamp: string;
  meta?: {
    analysis?: Record<string, unknown>;
    response_time_ms?: number;
  } | null;
}

export interface SessionDetail {
  id: string;
  created_at: string;
  title: string;
  messages: SessionMessage[];
}

@Injectable({ providedIn: 'root' })
export class HistoryService {
  private readonly apiUrl = 'http://localhost:8000/api';

  constructor(private http: HttpClient) {}

  getSessions(): Observable<SessionSummary[]> {
    return this.http.get<SessionSummary[]>(`${this.apiUrl}/history`);
  }

  getSession(id: string): Observable<SessionDetail> {
    return this.http.get<SessionDetail>(`${this.apiUrl}/history/${id}`);
  }

  deleteSession(id: string): Observable<{ message: string }> {
    return this.http.delete<{ message: string }>(`${this.apiUrl}/history/${id}`);
  }
}
