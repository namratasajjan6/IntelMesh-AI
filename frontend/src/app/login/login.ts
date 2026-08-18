import { Component, OnInit, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { InputTextModule } from 'primeng/inputtext';
import { PasswordModule } from 'primeng/password';
import { ButtonModule } from 'primeng/button';
import { MessageService } from 'primeng/api';
import { AuthService } from '../services/auth.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink, InputTextModule, PasswordModule, ButtonModule],
  templateUrl: './login.html',
  styleUrl: './login.scss',
})
export class LoginComponent implements OnInit {
  username = '';
  password = '';
  loading = signal(false);
  error = signal('');
  sessionExpired = signal(false);

  constructor(
    private auth: AuthService,
    private router: Router,
    private messageService: MessageService,
  ) {}

  ngOnInit(): void {
    if (this.auth.isLoggedIn()) {
      this.router.navigate(['/chat']);
      return;
    }
    if (this.auth.sessionExpired()) {
      this.sessionExpired.set(true);
      this.messageService.add({
        severity: 'warn',
        summary: 'Session Expired',
        detail: 'Your session has expired. Please log in again.',
        life: 5000,
      });
    }
  }

  onSubmit(): void {
    if (!this.username.trim() || !this.password.trim()) return;

    this.loading.set(true);
    this.error.set('');
    this.sessionExpired.set(false);

    this.auth.login(this.username, this.password).subscribe({
      next: () => {
        this.loading.set(false);
        this.router.navigate(['/chat']);
      },
      error: () => {
        this.loading.set(false);
        this.error.set('Invalid username or password');
      },
    });
  }

  showRegister = false;
  regUsername = '';
  regPassword = '';
  regLoading = signal(false);
  regError = signal('');

  onRegister(): void {
    if (!this.regUsername.trim() || !this.regPassword.trim()) return;

    this.regLoading.set(true);
    this.regError.set('');

    this.auth.register(this.regUsername.trim(), this.regPassword).subscribe({
      next: () => {
        this.regLoading.set(false);
        this.showRegister = false;
        this.router.navigate(['/chat']);
      },
      error: (err) => {
        this.regLoading.set(false);
        this.regError.set(err.error?.detail || 'Registration failed. Please try again.');
      },
    });
  }
}
