import { Component, signal, ElementRef, ViewChild, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { ChatService, ChatResponse, StreamEvent } from '../services/chat.service';
import { HistoryService, SessionSummary, SessionDetail } from '../services/history.service';
import { AuthService } from '../services/auth.service';
import { ThemeService } from '../services/theme.service';

interface Message {
  role: 'user' | 'ai';
  text: string;
  timestamp: Date;
  meta?: ChatResponse;
  showDetails?: boolean;
  streaming?: boolean;
  sources?: string[];
  showSources?: boolean;
}

@Component({
  selector: 'app-chat',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './chat.html',
  styleUrl: './chat.scss',
})
export class ChatComponent implements OnInit {
  @ViewChild('messagesContainer') private messagesContainer!: ElementRef;
  @ViewChild('chatInput') private chatInput!: ElementRef<HTMLTextAreaElement>;

  messages = signal<Message[]>([]);
  userInput = '';
  loading = signal(false);
  isDark = false;

  // History sidebar
  sessions = signal<SessionSummary[]>([]);
  currentSessionId: string | null = null;
  sidebarOpen = signal(false);

  constructor(
    private chatService: ChatService,
    private historyService: HistoryService,
    public auth: AuthService,
    private themeService: ThemeService,
  ) {
    this.isDark = this.themeService.theme() === 'dark';
  }

  ngOnInit(): void {
    this.loadSessions();
  }

  toggleTheme(): void {
    this.themeService.toggle();
    this.isDark = this.themeService.theme() === 'dark';
  }

  logout(): void {
    this.auth.logout();
  }

  toggleSidebar(): void {
    this.sidebarOpen.update((v) => !v);
    if (this.sidebarOpen()) this.loadSessions();
  }

  loadSessions(): void {
    this.historyService.getSessions().subscribe({
      next: (s) => this.sessions.set(s),
      error: () => {},
    });
  }

  newChat(): void {
    this.currentSessionId = null;
    this.messages.set([]);
    this.sidebarOpen.set(false);
  }

  loadSession(session: SessionSummary): void {
    this.historyService.getSession(session.id).subscribe({
      next: (detail: SessionDetail) => {
        this.currentSessionId = detail.id;
        this.messages.set(
          detail.messages.map((m) => ({
            role: m.role === 'user' ? 'user' : 'ai',
            text: m.content,
            timestamp: new Date(m.timestamp),
            meta: m.meta as ChatResponse | undefined,
          }))
        );
        this.sidebarOpen.set(false);
        this.scrollToBottom();
      },
      error: () => {},
    });
  }

  deleteSession(event: Event, session: SessionSummary): void {
    event.stopPropagation();
    this.historyService.deleteSession(session.id).subscribe({
      next: () => {
        this.sessions.update((s) => s.filter((x) => x.id !== session.id));
        if (this.currentSessionId === session.id) {
          this.currentSessionId = null;
          this.messages.set([]);
        }
      },
      error: () => {},
    });
  }

  send(): void {
    const question = this.userInput.trim();
    if (!question || this.loading()) return;

    this.messages.update((msgs) => [
      ...msgs,
      { role: 'user', text: question, timestamp: new Date() },
    ]);
    this.userInput = '';
    this.loading.set(true);
    this.scrollToBottom();

    // Add a streaming AI message placeholder
    const aiMsgIdx = this.messages().length;
    this.messages.update((msgs) => [
      ...msgs,
      { role: 'ai', text: '', timestamp: new Date(), streaming: true },
    ]);

    this.chatService.sendMessageStream(question, this.currentSessionId ?? undefined).subscribe({
      next: (event: StreamEvent) => {
        if (event.type === 'session_id' && event.session_id) {
          this.currentSessionId = event.session_id;
        } else if (event.type === 'token' && event.token) {
          this.messages.update((msgs) => {
            const updated = [...msgs];
            updated[aiMsgIdx] = { ...updated[aiMsgIdx], text: updated[aiMsgIdx].text + event.token };
            return updated;
          });
          this.scrollToBottom();
        } else if (event.type === 'done') {
          this.messages.update((msgs) => {
            const updated = [...msgs];
            updated[aiMsgIdx] = {
              ...updated[aiMsgIdx],
              streaming: false,
              sources: event.sources ?? [],
              meta: {
                answer: updated[aiMsgIdx].text,
                query: question,
                optimized_query: question,
                retrieved_chunks: event.sources ?? [],
                response_time_ms: event.response_time_ms ?? 0,
                analysis: event.analysis ?? null,
                session_id: this.currentSessionId,
              },
            };
            return updated;
          });
          this.loading.set(false);
          this.scrollToBottom();
          this.refocusInput();
          this.loadSessions();
        } else if (event.type === 'error') {
          this.messages.update((msgs) => {
            const updated = [...msgs];
            updated[aiMsgIdx] = { ...updated[aiMsgIdx], text: 'Sorry, something went wrong. Please try again.', streaming: false };
            return updated;
          });
          this.loading.set(false);
          this.refocusInput();
        }
      },
      error: () => {
        this.messages.update((msgs) => {
          const updated = [...msgs];
          updated[aiMsgIdx] = { ...updated[aiMsgIdx], text: 'Sorry, something went wrong. Please try again.', streaming: false };
          return updated;
        });
        this.loading.set(false);
        this.scrollToBottom();
        this.refocusInput();
      },
    });
  }

  onKeydown(event: KeyboardEvent): void {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      this.send();
    }
  }

  private scrollToBottom(): void {
    setTimeout(() => {
      const el = this.messagesContainer?.nativeElement;
      if (el) el.scrollTop = el.scrollHeight;
    }, 50);
  }

  private refocusInput(): void {
    setTimeout(() => this.chatInput?.nativeElement?.focus(), 0);
  }
}

