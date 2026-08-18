import { Injectable, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { tap } from 'rxjs';

interface LoginResponse {
  access_token: string;
  token_type: string;
  username: string;
}

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly apiUrl = 'http://localhost:8000/api';
  private readonly TOKEN_KEY = 'access_token';
  private readonly USER_KEY = 'username';

  isLoggedIn = signal(this.hasToken());
  username = signal(this.storedUsername());
  sessionExpired = signal(false);

  constructor(private http: HttpClient, private router: Router) {}

  login(username: string, password: string) {
    return this.http
      .post<LoginResponse>(`${this.apiUrl}/auth/login`, { username, password })
      .pipe(
        tap((res) => {
          localStorage.setItem(this.TOKEN_KEY, res.access_token);
          localStorage.setItem(this.USER_KEY, res.username);
          this.isLoggedIn.set(true);
          this.username.set(res.username);
          this.sessionExpired.set(false);
        })
      );
  }

  logout(): void {
    localStorage.removeItem(this.TOKEN_KEY);
    localStorage.removeItem(this.USER_KEY);
    this.isLoggedIn.set(false);
    this.username.set('');
    this.router.navigate(['/login']);
  }

  expireSession(): void {
    localStorage.removeItem(this.TOKEN_KEY);
    localStorage.removeItem(this.USER_KEY);
    this.isLoggedIn.set(false);
    this.username.set('');
    this.sessionExpired.set(true);
    this.router.navigate(['/login']);
  }

  getToken(): string | null {
    return localStorage.getItem(this.TOKEN_KEY);
  }

  register(username: string, password: string) {
    return this.http
      .post<LoginResponse>(`${this.apiUrl}/auth/register`, { username, password })
      .pipe(
        tap((res) => {
          localStorage.setItem(this.TOKEN_KEY, res.access_token);
          localStorage.setItem(this.USER_KEY, res.username);
          this.isLoggedIn.set(true);
          this.username.set(res.username);
          this.sessionExpired.set(false);
        })
      );
  }

  private hasToken(): boolean {
    return !!localStorage.getItem(this.TOKEN_KEY);
  }

  private storedUsername(): string {
    return localStorage.getItem(this.USER_KEY) ?? '';
  }
}
