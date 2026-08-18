import { Component, inject, signal, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { UploadService, UploadResponse, UploadedDoc } from '../services/upload.service';
import { AuthService } from '../services/auth.service';
import { ThemeService } from '../services/theme.service';

@Component({
  selector: 'app-upload',
  standalone: true,
  imports: [CommonModule, RouterLink, FormsModule],
  templateUrl: './upload.html',
  styleUrl: './upload.scss',
})
export class UploadComponent implements OnInit {
  private uploadService = inject(UploadService);
  auth = inject(AuthService);
  theme = inject(ThemeService);

  selectedFile: File | null = null;
  uploading = signal(false);
  successMsg = signal('');
  errorMsg = signal('');
  uploadedDocs = signal<UploadedDoc[]>([]);
  deletingDoc = signal<string | null>(null);
  isDark = false;

  ngOnInit(): void {
    this.isDark = this.theme.theme() === 'dark';
    this.loadUploads();
  }

  toggleTheme(): void {
    this.theme.toggle();
    this.isDark = this.theme.theme() === 'dark';
  }

  logout(): void {
    this.auth.logout();
  }

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    if (input.files && input.files.length > 0) {
      this.selectedFile = input.files[0];
      this.successMsg.set('');
      this.errorMsg.set('');
    }
  }

  upload(): void {
    if (!this.selectedFile) return;

    this.uploading.set(true);
    this.successMsg.set('');
    this.errorMsg.set('');

    this.uploadService.uploadFile(this.selectedFile).subscribe({
      next: (res: UploadResponse) => {
        this.successMsg.set(`${res.message} — ${res.chunks_added} chunks added from "${res.filename}"`);
        this.selectedFile = null;
        this.uploading.set(false);
        this.loadUploads();
        // Reset file input
        const fileInput = document.getElementById('fileInput') as HTMLInputElement;
        if (fileInput) fileInput.value = '';
      },
      error: (err) => {
        const detail = err.error?.detail || 'Upload failed. Please try again.';
        this.errorMsg.set(detail);
        this.uploading.set(false);
      },
    });
  }

  deleteDoc(filename: string): void {
    if (!confirm(`Remove "${filename}" from the knowledge base?`)) return;
    this.deletingDoc.set(filename);
    this.uploadService.deleteUpload(filename).subscribe({
      next: () => {
        this.successMsg.set(`"${filename}" removed successfully.`);
        this.errorMsg.set('');
        this.deletingDoc.set(null);
        this.loadUploads();
      },
      error: (err) => {
        this.errorMsg.set(err.error?.detail || 'Failed to delete document.');
        this.deletingDoc.set(null);
      },
    });
  }

  private loadUploads(): void {
    this.uploadService.listUploads().subscribe({
      next: (docs) => this.uploadedDocs.set(docs),
      error: () => {},
    });
  }
}
