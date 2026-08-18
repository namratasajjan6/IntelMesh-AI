import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { AuthService } from './auth.service';

export interface ChatResponse {
  answer: string;
  query: string;
  optimized_query: string;
  retrieved_chunks: string[];
  response_time_ms: number;
  analysis: {
    query_type: string;
    context_quality: string;
    answer_quality: string;
    missing_information: string;
    suggestions: string[];
  } | null;
  session_id: string | null;
}

export interface StreamEvent {
  type: 'session_id' | 'token' | 'done' | 'error';
  token?: string;
  session_id?: string;
  sources?: string[];
  analysis?: ChatResponse['analysis'];
  response_time_ms?: number;
  message?: string;
}

@Injectable({ providedIn: 'root' })
export class ChatService {
  private readonly apiUrl = 'http://localhost:8000/api';

  constructor(private http: HttpClient, private auth: AuthService) {}

  sendMessage(query: string, sessionId?: string): Observable<ChatResponse> {
    return this.http.post<ChatResponse>(`${this.apiUrl}/chat`, { query, session_id: sessionId });
  }

  sendMessageStream(query: string, sessionId?: string): Observable<StreamEvent> {
    return new Observable<StreamEvent>((subscriber) => {
      const controller = new AbortController();
      const token = this.auth.getToken();

      fetch(`${this.apiUrl}/chat/stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({ query, session_id: sessionId }),
        signal: controller.signal,
      })
        .then((response) => {
          if (!response.ok) {
            subscriber.error(new Error(`HTTP ${response.status}`));
            return;
          }
          const reader = response.body!.getReader();
          const decoder = new TextDecoder();
          let buffer = '';

          const read = () => {
            reader.read().then(({ done, value }) => {
              if (done) {
                subscriber.complete();
                return;
              }
              buffer += decoder.decode(value, { stream: true });
              const lines = buffer.split('\n');
              buffer = lines.pop() ?? '';
              for (const line of lines) {
                if (line.startsWith('data: ')) {
                  try {
                    const event: StreamEvent = JSON.parse(line.slice(6));
                    subscriber.next(event);
                  } catch {}
                }
              }
              read();
            });
          };
          read();
        })
        .catch((err) => {
          if (err.name !== 'AbortError') subscriber.error(err);
        });

      return () => controller.abort();
    });
  }
}
