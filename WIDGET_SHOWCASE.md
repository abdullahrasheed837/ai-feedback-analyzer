# 🎨 AI Feedback Widget - Visual Showcase & Integration Guide

## 📱 Widget Appearance

### Trigger Button (Closed State)
```
┌─────────────────────────┐
│                         │
│   Your Website Content  │
│                         │
│                         │
│              ┌─────────┐│
│              │💬 Feedback││ ← Floating button
│              └─────────┘│   (bottom-right)
└─────────────────────────┘
```

### Modal (Open State)
```
┌─────────────────────────────────────────┐
│ ████████████████████████████████████████ │ ← Dark overlay
│ ██                                 ██ │
│ ██  ┌─────────────────────────────┐ ██ │
│ ██  │ Share your feedback      ×  │ ██ │ ← Modal header
│ ██  ├─────────────────────────────┤ ██ │
│ ██  │ ┌─────────────────────────┐ │ ██ │
│ ██  │ │ Tell us what you think..│ │ ██ │ ← Textarea
│ ██  │ │                         │ │ ██ │
│ ██  │ │                         │ │ ██ │
│ ██  │ └─────────────────────────┘ │ ██ │
│ ██  │ ┌─────────────────────────┐ │ ██ │
│ ██  │ │ your@email.com (optional)│ │ ██ │ ← Email (optional)
│ ██  │ └─────────────────────────┘ │ ██ │
│ ██  │          [Cancel] [Send Feedback] │ ← Action buttons
│ ██  └─────────────────────────────┘ ██ │
│ ████████████████████████████████████████ │
└─────────────────────────────────────────┘
```

## 🎯 Real-World Examples

### 1. E-commerce Website
```html
<!DOCTYPE html>
<html>
<head>
    <title>My Online Store</title>
</head>
<body>
    <!-- Your website content -->
    <header>My Store</header>
    <main>Product listings...</main>
    
    <!-- AI Feedback Widget Integration -->
    <script src="https://cdn.aifeedback.com/widget.js"></script>
    <script>
    window.AIFeedbackConfig = {
        apiKey: "afa_abc123...",
        position: "bottom-right",
        collectEmail: true,
        triggerText: "💬 Feedback",
        theme: {
            primaryColor: "#ff6b35",  // Your brand color
            backgroundColor: "#ffffff"
        }
    };
    </script>
</body>
</html>
```

### 2. SaaS Dashboard
```html
<!DOCTYPE html>
<html>
<head>
    <title>Analytics Dashboard</title>
</head>
<body>
    <!-- Your SaaS app -->
    <nav>Dashboard Navigation</nav>
    <main>Charts and data...</main>
    
    <!-- Widget with custom positioning -->
    <script src="https://cdn.aifeedback.com/widget.js"></script>
    <script>
    window.AIFeedbackConfig = {
        apiKey: "afa_xyz789...",
        position: "bottom-left",  // Different position
        collectEmail: false,      // Don't collect email (users are logged in)
        collectMetadata: true,    // Collect page context
        triggerText: "🚀 Feedback",
        theme: {
            primaryColor: "#6366f1",
            textColor: "#1f2937"
        }
    };
    </script>
</body>
</html>
```

### 3. React Application
```jsx
// React component integration
import { useEffect } from 'react';

function App() {
    useEffect(() => {
        // Load widget script
        const script = document.createElement('script');
        script.src = 'https://cdn.aifeedback.com/widget.js';
        script.onload = () => {
            // Initialize widget after script loads
            window.initAIFeedbackWidget({
                apiKey: process.env.REACT_APP_FEEDBACK_API_KEY,
                position: "bottom-right",
                collectEmail: true,
                theme: {
                    primaryColor: "#3b82f6"
                }
            });
        };
        document.head.appendChild(script);
        
        return () => {
            // Cleanup on unmount
            if (window.feedbackWidget) {
                window.feedbackWidget.destroy();
            }
        };
    }, []);

    return (
        <div className="App">
            {/* Your React app content */}
            <h1>My React App</h1>
        </div>
    );
}
```

### 4. Vue.js Application
```vue
<template>
    <div id="app">
        <!-- Your Vue app content -->
        <h1>My Vue App</h1>
    </div>
</template>

<script>
export default {
    name: 'App',
    mounted() {
        // Load and initialize widget
        this.loadFeedbackWidget();
    },
    beforeDestroy() {
        // Cleanup
        if (window.feedbackWidget) {
            window.feedbackWidget.destroy();
        }
    },
    methods: {
        loadFeedbackWidget() {
            const script = document.createElement('script');
            script.src = 'https://cdn.aifeedback.com/widget.js';
            script.onload = () => {
                window.initAIFeedbackWidget({
                    apiKey: process.env.VUE_APP_FEEDBACK_API_KEY,
                    position: "bottom-right",
                    collectEmail: true
                });
            };
            document.head.appendChild(script);
        }
    }
}
</script>
```

## 🎨 Visual Customization Examples

### Different Positions
```css
/* bottom-right (default) */
position: fixed;
bottom: 20px;
right: 20px;

/* bottom-left */
position: fixed;
bottom: 20px;
left: 20px;

/* top-right */
position: fixed;
top: 20px;
right: 20px;

/* top-left */
position: fixed;
top: 20px;
left: 20px;
```

### Theme Variations

#### 1. Corporate Blue Theme
```javascript
theme: {
    primaryColor: "#1e40af",     // Corporate blue
    textColor: "#1f2937",        // Dark gray
    backgroundColor: "#ffffff"    // White
}
```

#### 2. Startup Orange Theme
```javascript
theme: {
    primaryColor: "#ea580c",     // Vibrant orange
    textColor: "#0f172a",        // Almost black
    backgroundColor: "#fefefe"    // Off-white
}
```

#### 3. Dark Mode Theme
```javascript
theme: {
    primaryColor: "#7c3aed",     // Purple
    textColor: "#f8fafc",        // Light gray
    backgroundColor: "#1e293b"    // Dark background
}
```

## 📱 Mobile Responsiveness

The widget automatically adapts to mobile devices:

### Desktop View
```
                    ┌─────────────┐
                    │💬 Feedback   │ ← 160px wide
                    └─────────────┘
```

### Mobile View
```
              ┌───────────┐
              │💬          │ ← 60px wide (icon only)
              └───────────┘
```

### Modal on Mobile
- Full-screen overlay on small screens
- Touch-friendly buttons and inputs
- Optimized keyboard interaction

## 🔧 Advanced Configuration

### Custom Metadata Collection
```javascript
window.AIFeedbackConfig = {
    apiKey: "your_api_key",
    collectMetadata: true,
    // Custom metadata function
    customMetadata: function() {
        return {
            user_plan: "premium",
            feature_flag: "new_ui_enabled",
            session_id: getSessionId(),
            user_segment: getUserSegment()
        };
    }
};
```

### Conditional Display
```javascript
// Only show widget on specific pages
if (window.location.pathname === '/dashboard') {
    window.AIFeedbackConfig = {
        apiKey: "your_api_key",
        triggerText: "💡 Improve Dashboard"
    };
}

// Show different messages based on user type
const isFreeTier = checkUserPlan() === 'free';
window.AIFeedbackConfig = {
    apiKey: "your_api_key",
    triggerText: isFreeTier ? "📝 Feedback" : "⭐ VIP Feedback",
    placeholderText: isFreeTier 
        ? "Help us improve..." 
        : "As a VIP user, your feedback is especially valuable..."
};
```

## 🚀 Integration Checklist

### ✅ Before Going Live:

1. **Get API Key**
   - Sign up at your dashboard
   - Copy your unique API key
   - Test with demo mode first

2. **Choose Configuration**
   - Select position (bottom-right recommended)
   - Set brand colors to match your site
   - Decide on email collection

3. **Add to Website**
   - Include script tag in HTML `<head>` or before `</body>`
   - Add configuration script
   - Test on different pages

4. **Test Functionality**
   - Submit test feedback
   - Check dashboard for received feedback
   - Verify AI categorization works
   - Test on mobile devices

5. **Monitor & Optimize**
   - Check dashboard analytics
   - Review categorized feedback
   - Adjust configuration as needed
   - Set up n8n workflows for notifications

## 📊 What Happens After Integration

1. **User submits feedback** → Widget captures text, email (optional), page URL, metadata
2. **Data sent to API** → Authenticated with your API key, stored in database
3. **AI processes feedback** → Categorizes, analyzes sentiment, assigns priority
4. **Workflows triggered** → n8n sends to Slack, creates Jira tickets, updates Notion
5. **Dashboard updated** → Real-time analytics, charts, and insights available
6. **Reports generated** → Weekly summaries sent to your team

The widget is designed to be completely plug-and-play - just add the two script tags and you're collecting AI-analyzed feedback instantly!