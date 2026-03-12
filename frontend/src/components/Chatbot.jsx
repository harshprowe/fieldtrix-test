/**
 * AI Chatbot Component
 * Natural language interface for querying analytics data
 */
import { useState, useEffect, useRef } from "react";
import { sendChatQuery, getChatSuggestions } from "../api/chatbot";
import { useAuth } from "../context/AuthContext";

const styles = {
  container: {
    display: "flex",
    flexDirection: "column",
    height: "600px",
    background: "#fff",
    borderRadius: 12,
    boxShadow: "0 2px 8px rgba(0,0,0,0.1)",
    overflow: "hidden"
  },
  header: {
    padding: "16px 20px",
    background: "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
    color: "#fff",
    display: "flex",
    alignItems: "center",
    gap: 12
  },
  headerIcon: {
    fontSize: 24
  },
  headerText: {
    margin: 0,
    fontSize: 18,
    fontWeight: 700
  },
  headerSubtext: {
    margin: 0,
    fontSize: 12,
    opacity: 0.9
  },
  messagesContainer: {
    flex: 1,
    overflowY: "auto",
    padding: 20,
    display: "flex",
    flexDirection: "column",
    gap: 16,
    background: "#f9fafb"
  },
  message: {
    maxWidth: "75%",
    padding: "12px 16px",
    borderRadius: 12,
    fontSize: 14,
    lineHeight: 1.5,
    wordWrap: "break-word"
  },
  userMessage: {
    alignSelf: "flex-end",
    background: "#667eea",
    color: "#fff",
    borderBottomRightRadius: 4
  },
  botMessage: {
    alignSelf: "flex-start",
    background: "#fff",
    color: "#1f2937",
    border: "1px solid #e5e7eb",
    borderBottomLeftRadius: 4
  },
  errorMessage: {
    alignSelf: "flex-start",
    background: "#fef2f2",
    color: "#991b1b",
    border: "1px solid #fecaca",
    borderBottomLeftRadius: 4
  },
  timestamp: {
    fontSize: 11,
    color: "#9ca3af",
    marginTop: 4,
    fontStyle: "italic"
  },
  suggestionsContainer: {
    padding: "16px 20px",
    background: "#fff",
    borderTop: "1px solid #e5e7eb",
    display: "flex",
    flexWrap: "wrap",
    gap: 8
  },
  suggestionButton: {
    padding: "6px 12px",
    fontSize: 13,
    background: "#f3f4f6",
    border: "1px solid #e5e7eb",
    borderRadius: 20,
    cursor: "pointer",
    transition: "all 0.2s",
    fontFamily: "inherit"
  },
  inputContainer: {
    padding: "16px 20px",
    background: "#fff",
    borderTop: "1px solid #e5e7eb",
    display: "flex",
    gap: 12
  },
  input: {
    flex: 1,
    padding: "10px 16px",
    fontSize: 14,
    border: "1px solid #d1d5db",
    borderRadius: 24,
    outline: "none",
    fontFamily: "inherit"
  },
  sendButton: {
    padding: "10px 24px",
    fontSize: 14,
    fontWeight: 600,
    background: "#667eea",
    color: "#fff",
    border: "none",
    borderRadius: 24,
    cursor: "pointer",
    transition: "all 0.2s",
    fontFamily: "inherit"
  },
  sendButtonDisabled: {
    opacity: 0.5,
    cursor: "not-allowed"
  },
  welcomeMessage: {
    textAlign: "center",
    padding: "40px 20px",
    color: "#6b7280"
  },
  welcomeIcon: {
    fontSize: 48,
    marginBottom: 16
  },
  welcomeTitle: {
    fontSize: 18,
    fontWeight: 600,
    color: "#1f2937",
    marginBottom: 8
  },
  welcomeText: {
    fontSize: 14,
    color: "#6b7280",
    marginBottom: 24
  },
  typing: {
    display: "flex",
    gap: 4,
    padding: "12px 16px"
  },
  typingDot: {
    width: 8,
    height: 8,
    background: "#9ca3af",
    borderRadius: "50%",
    animation: "typing 1.4s infinite"
  }
};

// CSS for typing animation
const styleSheet = document.createElement("style");
styleSheet.textContent = `
  @keyframes typing {
    0%, 60%, 100% { transform: translateY(0); }
    30% { transform: translateY(-10px); }
  }
  .typing-dot:nth-child(2) { animation-delay: 0.2s; }
  .typing-dot:nth-child(3) { animation-delay: 0.4s; }
`;
document.head.appendChild(styleSheet);

export default function Chatbot() {
  const { user } = useAuth();
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [suggestions, setSuggestions] = useState([]);
  const messagesEndRef = useRef(null);

  // Load suggestions on mount
  useEffect(() => {
    const fetchSuggestions = async () => {
      try {
        const response = await getChatSuggestions();
        if (response.ok) {
          setSuggestions(response.data);
        }
      } catch (error) {
        console.error("Failed to load suggestions:", error);
      }
    };
    fetchSuggestions();
  }, []);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const handleSend = async (queryText = null) => {
    const query = queryText || input.trim();
    if (!query || loading) return;

    // Add user message
    const userMessage = {
      id: Date.now(),
      type: "user",
      text: query,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };
    setMessages(prev => [...prev, userMessage]);
    setInput("");
    setLoading(true);

    try {
      const response = await sendChatQuery(query);
      
      // Add bot response
      const botMessage = {
        id: Date.now() + 1,
        type: response.type || "bot",
        text: response.response,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        data: response.data
      };
      
      setTimeout(() => {
        setMessages(prev => [...prev, botMessage]);
        setLoading(false);
      }, 500); // Simulate typing delay
      
    } catch (error) {
      const errorMessage = {
        id: Date.now() + 1,
        type: "error",
        text: "Sorry, I encountered an error processing your request. Please try again.",
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      setMessages(prev => [...prev, errorMessage]);
      setLoading(false);
    }
  };

  const handleSuggestionClick = (suggestion) => {
    handleSend(suggestion);
  };

  const handleKeyPress = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const getMessageStyle = (type) => {
    if (type === "user") return { ...styles.message, ...styles.userMessage };
    if (type === "error" || type === "permission_denied") return { ...styles.message, ...styles.errorMessage };
    return { ...styles.message, ...styles.botMessage };
  };

  const formatMessage = (text) => {
    // Convert markdown-style bold (**text**) to actual bold
    return text.split('\n').map((line, i) => {
      const parts = line.split(/(\*\*.*?\*\*)/g);
      return (
        <div key={i} style={{ marginBottom: line ? 8 : 0 }}>
          {parts.map((part, j) => {
            if (part.startsWith('**') && part.endsWith('**')) {
              return <strong key={j}>{part.slice(2, -2)}</strong>;
            }
            return <span key={j}>{part}</span>;
          })}
        </div>
      );
    });
  };

  return (
    <div style={styles.container}>
      {/* Header */}
      <div style={styles.header}>
        <span style={styles.headerIcon}>🤖</span>
        <div>
          <h3 style={styles.headerText}>AI Assistant</h3>
          <p style={styles.headerSubtext}>Ask me anything about your data</p>
        </div>
      </div>

      {/* Messages */}
      <div style={styles.messagesContainer}>
        {messages.length === 0 && !loading && (
          <div style={styles.welcomeMessage}>
            <div style={styles.welcomeIcon}>👋</div>
            <h4 style={styles.welcomeTitle}>Hello, {user?.first_name}!</h4>
            <p style={styles.welcomeText}>
              I'm your AI assistant. Ask me questions about your sales data, activities, team, or performance.
              <br />Try clicking a suggestion below to get started!
            </p>
          </div>
        )}

        {messages.map((msg) => (
          <div key={msg.id}>
            <div style={getMessageStyle(msg.type)}>
              {formatMessage(msg.text)}
            </div>
            <div style={{ 
              ...styles.timestamp, 
              textAlign: msg.type === "user" ? "right" : "left",
              marginLeft: msg.type === "user" ? "auto" : 0,
              marginRight: msg.type === "user" ? 0 : "auto",
              maxWidth: "75%"
            }}>
              {msg.timestamp}
            </div>
          </div>
        ))}

        {loading && (
          <div style={{ ...styles.message, ...styles.botMessage }}>
            <div style={styles.typing}>
              <div className="typing-dot" style={styles.typingDot} />
              <div className="typing-dot" style={styles.typingDot} />
              <div className="typing-dot" style={styles.typingDot} />
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Suggestions */}
      {suggestions.length > 0 && messages.length < 3 && (
        <div style={styles.suggestionsContainer}>
          {suggestions.slice(0, 4).map((suggestion, idx) => (
            <button
              key={idx}
              style={styles.suggestionButton}
              onClick={() => handleSuggestionClick(suggestion)}
              onMouseEnter={(e) => {
                e.target.style.background = "#e5e7eb";
                e.target.style.borderColor = "#d1d5db";
              }}
              onMouseLeave={(e) => {
                e.target.style.background = "#f3f4f6";
                e.target.style.borderColor = "#e5e7eb";
              }}
            >
              {suggestion}
            </button>
          ))}
        </div>
      )}

      {/* Input */}
      <div style={styles.inputContainer}>
        <input
          type="text"
          placeholder="Type your question here..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          style={styles.input}
          disabled={loading}
          onFocus={(e) => e.target.style.borderColor = "#667eea"}
          onBlur={(e) => e.target.style.borderColor = "#d1d5db"}
        />
        <button
          onClick={() => handleSend()}
          disabled={!input.trim() || loading}
          style={{
            ...styles.sendButton,
            ...((!input.trim() || loading) && styles.sendButtonDisabled)
          }}
          onMouseEnter={(e) => {
            if (!loading && input.trim()) {
              e.target.style.background = "#5568d3";
            }
          }}
          onMouseLeave={(e) => {
            e.target.style.background = "#667eea";
          }}
        >
          {loading ? "..." : "Send"}
        </button>
      </div>
    </div>
  );
}
