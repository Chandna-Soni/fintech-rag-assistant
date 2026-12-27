import { Component, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

interface Source {
  source_id: number;
  file: string;
  page: number;
}

interface ChatMessage {
  question: string;
  answer: string;
  sources: Source[];
  loading?: boolean;
  error?: boolean;
}

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App {
  question = '';
  messages: ChatMessage[] = [];
  isLoading = false;

  private apiUrl = 'https://fintech-rag-backend.onrender.com/ask';

  constructor(
  private http: HttpClient,
  private cdr: ChangeDetectorRef
  ) {}

  askQuestion(): void {
    const userQuestion = this.question.trim();

    if (!userQuestion || this.isLoading) {
      return;
    }

    this.question = '';
    this.isLoading = true;

    const message: ChatMessage = {
      question: userQuestion,
      answer: '',
      sources: [],
      loading: true
    };

    this.messages.push(message);

    this.http.post<any>(this.apiUrl, {
      question: userQuestion
    }).subscribe({
      next: (response) => {
      message.answer = response.answer;
      message.sources = response.sources || [];
      message.loading = false;
      this.isLoading = false;

        this.cdr.markForCheck();
      },
      error: (error) => {
        message.answer =
          error.error?.detail ||
          'Unable to connect to the server. Please check whether the backend is running.';
        message.loading = false;
        message.error = true;
        this.isLoading = false;

          this.cdr.markForCheck();
      }
    });
  }

  clearChat(): void {
    if (!this.isLoading) {
      this.messages = [];
    }
  }
}