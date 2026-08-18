import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface UploadResponse {
  message: string;
  filename: string;
  chunks_added: number;
  total_chunks: number;
}

export interface UploadedDoc {
  filename: string;
  source: string;
  upload_timestamp: string;
  num_chunks: number;
}

@Injectable({ providedIn: 'root' })
export class UploadService {
  private readonly apiUrl = 'http://localhost:8000/api';

  constructor(private http: HttpClient) {}

  uploadFile(file: File): Observable<UploadResponse> {
    const formData = new FormData();
    formData.append('file', file);
    return this.http.post<UploadResponse>(`${this.apiUrl}/upload`, formData);
  }

  listUploads(): Observable<UploadedDoc[]> {
    return this.http.get<UploadedDoc[]>(`${this.apiUrl}/uploads`);
  }

  deleteUpload(filename: string): Observable<{ message: string }> {
    return this.http.delete<{ message: string }>(`${this.apiUrl}/uploads/${encodeURIComponent(filename)}`);
  }
}
