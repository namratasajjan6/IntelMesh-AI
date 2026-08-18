import { Component, OnInit, signal, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { AuthService } from '../services/auth.service';
import { ThemeService } from '../services/theme.service';
import { HistoryService, SessionSummary } from '../services/history.service';

interface HealthStats {
  status: string;
  model: string;
  chunk_count: number;
  uploaded_docs: number;
  uptime: string;
  version: string;
}

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.scss',
})
export class DashboardComponent implements OnInit {
  private http = inject(HttpClient);
  auth = inject(AuthService);
  private themeService = inject(ThemeService);
  private historyService = inject(HistoryService);

  isDark = false;
  health = signal<HealthStats | null>(null);
  sessions = signal<SessionSummary[]>([]);
  totalMessages = signal(0);
  loadingHealth = signal(true);

  ngOnInit(): void {
    this.isDark = this.themeService.theme() === 'dark';
    this.loadHealth();
    this.loadHistory();
  }

  toggleTheme(): void {
    this.themeService.toggle();
    this.isDark = this.themeService.theme() === 'dark';
  }

  logout(): void {
    this.auth.logout();
  }

  private loadHealth(): void {
    this.http.get<HealthStats>('http://localhost:8000/api/health').subscribe({
      next: (h) => { this.health.set(h); this.loadingHealth.set(false); },
      error: () => this.loadingHealth.set(false),
    });
  }

  private loadHistory(): void {
    this.historyService.getSessions().subscribe({
      next: (sessions) => {
        this.sessions.set(sessions);
        this.totalMessages.set(sessions.reduce((sum, s) => sum + Math.floor(s.message_count / 2), 0));
      },
      error: () => {},
    });
  }
}
