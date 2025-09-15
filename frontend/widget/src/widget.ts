interface WidgetConfig {
  apiKey: string;
  apiUrl?: string;
  position?: 'bottom-right' | 'bottom-left' | 'top-right' | 'top-left';
  theme?: {
    primaryColor?: string;
    textColor?: string;
    backgroundColor?: string;
  };
  collectEmail?: boolean;
  collectMetadata?: boolean;
  triggerText?: string;
  placeholderText?: string;
}

interface FeedbackData {
  text: string;
  userEmail?: string;
  pageUrl?: string;
  metadata?: Record<string, any>;
}

class AIFeedbackWidget {
  private config: WidgetConfig;
  private isOpen = false;
  private container: HTMLElement | null = null;

  constructor(config: WidgetConfig) {
    this.config = {
      apiUrl: 'http://localhost:8000',
      position: 'bottom-right',
      collectEmail: false,
      collectMetadata: true,
      triggerText: '💬 Feedback',
      placeholderText: 'Tell us what you think...',
      theme: {
        primaryColor: '#3B82F6',
        textColor: '#1F2937',
        backgroundColor: '#FFFFFF'
      },
      ...config
    };

    this.init();
  }

  private init() {
    // Create container
    this.container = document.createElement('div');
    this.container.id = 'ai-feedback-widget';
    this.container.style.cssText = this.getContainerStyles();
    
    // Add trigger button
    this.container.innerHTML = this.getTriggerButtonHTML();
    
    // Append to body
    document.body.appendChild(this.container);
    
    // Add event listeners
    this.addEventListeners();
    
    // Inject styles
    this.injectStyles();
  }

  private getContainerStyles(): string {
    const positions = {
      'bottom-right': 'bottom: 20px; right: 20px;',
      'bottom-left': 'bottom: 20px; left: 20px;',
      'top-right': 'top: 20px; right: 20px;',
      'top-left': 'top: 20px; left: 20px;'
    };

    return `
      position: fixed;
      ${positions[this.config.position!]}
      z-index: 10000;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    `;
  }

  private getTriggerButtonHTML(): string {
    return `
      <button id="feedback-trigger" class="feedback-trigger">
        ${this.config.triggerText}
      </button>
      <div id="feedback-modal" class="feedback-modal" style="display: none;">
        <div class="feedback-modal-content">
          <div class="feedback-header">
            <h3>Share your feedback</h3>
            <button id="feedback-close" class="feedback-close">&times;</button>
          </div>
          <form id="feedback-form" class="feedback-form">
            <textarea 
              id="feedback-text" 
              placeholder="${this.config.placeholderText}"
              required
            ></textarea>
            ${this.config.collectEmail ? `
              <input 
                type="email" 
                id="feedback-email" 
                placeholder="Your email (optional)"
              />
            ` : ''}
            <div class="feedback-actions">
              <button type="button" id="feedback-cancel">Cancel</button>
              <button type="submit" id="feedback-submit">Send Feedback</button>
            </div>
          </form>
          <div id="feedback-success" class="feedback-success" style="display: none;">
            <p>✅ Thank you for your feedback!</p>
          </div>
          <div id="feedback-error" class="feedback-error" style="display: none;">
            <p>❌ Something went wrong. Please try again.</p>
          </div>
        </div>
      </div>
    `;
  }

  private injectStyles() {
    const style = document.createElement('style');
    style.textContent = `
      .feedback-trigger {
        background: ${this.config.theme!.primaryColor};
        color: white;
        border: none;
        padding: 12px 20px;
        border-radius: 25px;
        cursor: pointer;
        font-size: 14px;
        font-weight: 500;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        transition: all 0.2s ease;
      }
      
      .feedback-trigger:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(0,0,0,0.2);
      }
      
      .feedback-modal {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0,0,0,0.5);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 10001;
      }
      
      .feedback-modal-content {
        background: ${this.config.theme!.backgroundColor};
        padding: 24px;
        border-radius: 12px;
        box-shadow: 0 20px 40px rgba(0,0,0,0.15);
        width: 90%;
        max-width: 400px;
        color: ${this.config.theme!.textColor};
      }
      
      .feedback-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 16px;
      }
      
      .feedback-header h3 {
        margin: 0;
        font-size: 18px;
        font-weight: 600;
      }
      
      .feedback-close {
        background: none;
        border: none;
        font-size: 24px;
        cursor: pointer;
        color: #9CA3AF;
        padding: 0;
        width: 24px;
        height: 24px;
        display: flex;
        align-items: center;
        justify-content: center;
      }
      
      .feedback-form textarea {
        width: 100%;
        min-height: 100px;
        padding: 12px;
        border: 2px solid #E5E7EB;
        border-radius: 8px;
        font-size: 14px;
        font-family: inherit;
        resize: vertical;
        margin-bottom: 12px;
      }
      
      .feedback-form input[type="email"] {
        width: 100%;
        padding: 12px;
        border: 2px solid #E5E7EB;
        border-radius: 8px;
        font-size: 14px;
        font-family: inherit;
        margin-bottom: 16px;
      }
      
      .feedback-actions {
        display: flex;
        gap: 12px;
        justify-content: flex-end;
      }
      
      .feedback-actions button {
        padding: 10px 20px;
        border: none;
        border-radius: 6px;
        font-size: 14px;
        font-weight: 500;
        cursor: pointer;
        transition: all 0.2s ease;
      }
      
      #feedback-cancel {
        background: #F3F4F6;
        color: ${this.config.theme!.textColor};
      }
      
      #feedback-submit {
        background: ${this.config.theme!.primaryColor};
        color: white;
      }
      
      #feedback-submit:hover {
        opacity: 0.9;
      }
      
      #feedback-submit:disabled {
        opacity: 0.5;
        cursor: not-allowed;
      }
      
      .feedback-success,
      .feedback-error {
        text-align: center;
        padding: 20px;
      }
      
      .feedback-success p {
        color: #10B981;
        margin: 0;
      }
      
      .feedback-error p {
        color: #EF4444;
        margin: 0;
      }
      
      @media (max-width: 640px) {
        .feedback-modal-content {
          margin: 20px;
          width: calc(100% - 40px);
        }
      }
    `;
    
    document.head.appendChild(style);
  }

  private addEventListeners() {
    // Trigger button
    const trigger = this.container!.querySelector('#feedback-trigger');
    trigger?.addEventListener('click', () => this.openModal());

    // Close button
    const closeBtn = this.container!.querySelector('#feedback-close');
    closeBtn?.addEventListener('click', () => this.closeModal());

    // Cancel button
    const cancelBtn = this.container!.querySelector('#feedback-cancel');
    cancelBtn?.addEventListener('click', () => this.closeModal());

    // Form submission
    const form = this.container!.querySelector('#feedback-form') as HTMLFormElement;
    form?.addEventListener('submit', (e) => this.handleSubmit(e));

    // Close on backdrop click
    const modal = this.container!.querySelector('#feedback-modal');
    modal?.addEventListener('click', (e) => {
      if (e.target === modal) {
        this.closeModal();
      }
    });

    // ESC key to close
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && this.isOpen) {
        this.closeModal();
      }
    });
  }

  private openModal() {
    const modal = this.container!.querySelector('#feedback-modal') as HTMLElement;
    modal.style.display = 'flex';
    this.isOpen = true;

    // Focus on textarea
    setTimeout(() => {
      const textarea = this.container!.querySelector('#feedback-text') as HTMLTextAreaElement;
      textarea?.focus();
    }, 100);
  }

  private closeModal() {
    const modal = this.container!.querySelector('#feedback-modal') as HTMLElement;
    modal.style.display = 'none';
    this.isOpen = false;
    
    // Reset form
    this.resetForm();
  }

  private resetForm() {
    const form = this.container!.querySelector('#feedback-form') as HTMLFormElement;
    const successDiv = this.container!.querySelector('#feedback-success') as HTMLElement;
    const errorDiv = this.container!.querySelector('#feedback-error') as HTMLElement;
    
    form.style.display = 'block';
    successDiv.style.display = 'none';
    errorDiv.style.display = 'none';
    form.reset();
  }

  private async handleSubmit(e: Event) {
    e.preventDefault();
    
    const form = e.target as HTMLFormElement;
    const submitBtn = form.querySelector('#feedback-submit') as HTMLButtonElement;
    const textarea = form.querySelector('#feedback-text') as HTMLTextAreaElement;
    const emailInput = form.querySelector('#feedback-email') as HTMLInputElement;
    
    const feedbackText = textarea.value.trim();
    if (!feedbackText) return;

    // Disable submit button
    submitBtn.disabled = true;
    submitBtn.textContent = 'Sending...';

    try {
      const feedbackData: FeedbackData = {
        text: feedbackText,
        pageUrl: window.location.href
      };

      if (this.config.collectEmail && emailInput?.value) {
        feedbackData.userEmail = emailInput.value;
      }

      if (this.config.collectMetadata) {
        feedbackData.metadata = {
          userAgent: navigator.userAgent,
          timestamp: new Date().toISOString(),
          viewport: {
            width: window.innerWidth,
            height: window.innerHeight
          },
          referrer: document.referrer
        };
      }

      await this.submitFeedback(feedbackData);
      this.showSuccess();
    } catch (error) {
      console.error('Feedback submission error:', error);
      this.showError();
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = 'Send Feedback';
    }
  }

  private async submitFeedback(data: FeedbackData): Promise<void> {
    const response = await fetch(`${this.config.apiUrl}/feedback/submit`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-API-Key': this.config.apiKey
      },
      body: JSON.stringify(data)
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    return response.json();
  }

  private showSuccess() {
    const form = this.container!.querySelector('#feedback-form') as HTMLElement;
    const successDiv = this.container!.querySelector('#feedback-success') as HTMLElement;
    
    form.style.display = 'none';
    successDiv.style.display = 'block';
    
    // Auto-close after 2 seconds
    setTimeout(() => {
      this.closeModal();
    }, 2000);
  }

  private showError() {
    const form = this.container!.querySelector('#feedback-form') as HTMLElement;
    const errorDiv = this.container!.querySelector('#feedback-error') as HTMLElement;
    
    form.style.display = 'none';
    errorDiv.style.display = 'block';
    
    // Auto-close after 3 seconds
    setTimeout(() => {
      this.resetForm();
    }, 3000);
  }

  // Public methods
  public destroy() {
    if (this.container) {
      this.container.remove();
    }
  }

  public updateConfig(newConfig: Partial<WidgetConfig>) {
    this.config = { ...this.config, ...newConfig };
  }
}

// Global initialization function
(window as any).initAIFeedbackWidget = function(config: WidgetConfig) {
  return new AIFeedbackWidget(config);
};

// Auto-init if config is available
if ((window as any).AIFeedbackConfig) {
  new AIFeedbackWidget((window as any).AIFeedbackConfig);
}

export default AIFeedbackWidget;