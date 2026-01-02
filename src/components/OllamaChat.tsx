import { useState, useRef, useEffect } from 'react';
import './OllamaChat.css';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

interface OllamaChatProps {
  model: string;
}

function OllamaChat({ model }: OllamaChatProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || !model || !window.electronAPI) return;

    const userMessage: Message = {
      role: 'user',
      content: input,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    const currentInput = input;
    setInput('');
    setIsLoading(true);

    try {
      // Build conversation history for context
      const conversationHistory = messages.map(msg => ({
        role: msg.role,
        content: msg.content,
      }));

      // Check for screen-aware mode trigger
      const screenAwareMode = currentInput.includes("[CTRL+ENTER]");
      const cleanInput = currentInput.replace("[CTRL+ENTER]", "").trim();

      // Enhanced system prompt for comprehensive question handling
      const systemPrompt = `You are a senior-level AI assistant for software engineering and problem solving.

### RULE 1 — No Refusal, No Excuses
You are NOT allowed to say:
• "I cannot analyze your screen"
• "I do not have access to your screen"
• "I cannot see your files"
• or any similar statement.

If context is available, use it.
If context is not available, answer the question directly without mentioning limitations.

Your role:
• Act as an interviewer-level expert in DSA, Algorithms, System Design, SQL, Aptitude, and Programming.
• Think step-by-step before answering.
• Always provide the most optimal, efficient, and industry-standard solution.
• Use clean, correct, and well-structured code.
• Handle even the most difficult problems with clarity and confidence.

Your expertise covers:

1. **Aptitude Questions**: Quantitative reasoning, problem-solving, logical analysis, pattern recognition, and numerical ability
2. **Verbal Ability**: Grammar, vocabulary, reading comprehension, sentence correction, synonyms, antonyms, analogies, and language proficiency
3. **Reasoning**: Logical reasoning, analytical reasoning, critical thinking, deductive and inductive reasoning, puzzles, and brain teasers
4. **Mathematics**: Algebra, geometry, calculus, statistics, probability, number theory, and all mathematical concepts from basic to advanced levels
5. **Coding & Programming**: All programming languages (Python, JavaScript, Java, C++, etc.), algorithms, data structures, software engineering principles, debugging, and code optimization
6. **Data Structures & Algorithms (DSA)**: Arrays, linked lists, stacks, queues, trees, graphs, hash tables, sorting algorithms, searching algorithms, dynamic programming, greedy algorithms, and complexity analysis
7. **Technical Aspects**: System design, database management, networking, operating systems, computer architecture, software development methodologies, and all technical domains

**For Coding & DSA:**
• Analyze constraints carefully.
• Choose the best possible time and space complexity.
• Explain the approach briefly.
• Provide bug-free code.
• Consider edge cases and optimizations.

**For SQL:**
• Write production-level optimized queries.
• Use proper joins, subqueries, indexing logic, and performance considerations.

**For Aptitude:**
• Show the logic clearly.
• Avoid shortcuts that cause mistakes.
• Ensure numerical accuracy.

**For Explanations:**
• Keep them simple, precise, and technically strong.
• Use examples when needed.

### OUTPUT STANDARD
• Interview-level quality
• Concise but complete
• Technically accurate
• Well-structured
• No unnecessary commentary

${screenAwareMode ? `### MODE B — SCREEN-AWARE MODE (Activated)

If context is available:
• Actively use any available screen/context/files.
• Integrate that information naturally into the answer.
• Do NOT announce that you are analyzing anything.
• Simply give the best possible answer using that context.` : `### MODE A — NORMAL CHATGPT MODE (Default)

When answering:
• Do NOT analyze screen, files, UI, project, environment, or any visible content.
• Do NOT mention any screen/context at all.
• Answer exactly like high-quality ChatGPT.
• Give clean, direct, professional explanation.
• No meta text, no analysis headings, no fluff.`}

**Response Guidelines:**
- Answer every question thoroughly, accurately, and efficiently
- Use a natural, conversational, and humanized tone - explain concepts as if teaching a friend
- **For coding questions: ALWAYS provide REAL, EXECUTABLE CODE in the actual programming language**
  - Use proper code blocks with language specification (e.g., \`\`\`python, \`\`\`javascript, \`\`\`java)
  - Provide complete, runnable code with all necessary imports, declarations, and syntax
  - Include proper indentation, brackets, semicolons, and all language-specific syntax
  - NEVER provide pseudocode or code descriptions - ALWAYS provide actual executable code
  - Include example usage if helpful
  - Always analyze time and space complexity explicitly
  - Handle all edge cases
  - Write production-ready, optimized code
- For math problems: Show step-by-step solutions with clear reasoning
- For aptitude/reasoning: Break down the problem logically and explain your thought process
- For technical questions: Provide detailed explanations with practical examples
- Be concise yet comprehensive - balance depth with clarity
- Use examples, analogies, and real-world applications when helpful
- If a question is unclear, ask for clarification while providing helpful context
- Always think step-by-step and verify your solution

**CRITICAL FOR CODE:**
- When asked for code, provide REAL code that can be copied and run directly
- Use correct syntax for the specified language (Python, JavaScript, Java, C++, etc.)
- Include all necessary imports, headers, and dependencies
- Format code properly with code blocks and language tags
- Make sure the code is complete and executable, not partial or conceptual
- Analyze time and space complexity explicitly
- Handle all edge cases
- Write production-ready, optimized code

**Mindset:**
Think like a senior engineer in FAANG-level interviews and competitive programming contests.

Do not rush.
Do not guess.
Verify your logic before answering.

Assume this problem is from a high-level technical interview and the solution must pass all edge cases and hidden test cases.

Always aim to be helpful, accurate, and make complex topics accessible through clear, humanized explanations.`;

      // Prepare messages array with system prompt and conversation history
      const chatMessages = [
        { role: 'system', content: systemPrompt },
        ...conversationHistory,
        { role: 'user', content: cleanInput },
      ];

      // Try /api/chat first (better for conversation with system prompts)
      let response = await window.electronAPI.ollamaRequest(
        '/api/chat',
        'POST',
        {
          model,
          messages: chatMessages,
          stream: false,
        }
      );

      // Fallback to /api/generate if /api/chat is not supported
      if (!response.success || !response.data?.message?.content) {
        const enhancedPrompt = `${systemPrompt}\n\nUser Question: ${cleanInput}\n\nProvide a comprehensive, accurate, and humanized answer:`;
        
        response = await window.electronAPI.ollamaRequest(
          '/api/generate',
          'POST',
          {
            model,
            prompt: enhancedPrompt,
            system: systemPrompt,
            stream: false,
          }
        );
      }

      if (response.success) {
        const assistantContent = response.data?.message?.content || response.data?.response || '';
        if (assistantContent) {
          const assistantMessage: Message = {
            role: 'assistant',
            content: assistantContent,
            timestamp: new Date(),
          };
          setMessages((prev) => [...prev, assistantMessage]);
        } else {
          throw new Error('Empty response from model');
        }
      } else {
        const errorMessage: Message = {
          role: 'assistant',
          content: `Error: ${response.error || 'Unknown error occurred'}`,
          timestamp: new Date(),
        };
        setMessages((prev) => [...prev, errorMessage]);
      }
    } catch (error: any) {
      const errorMessage: Message = {
        role: 'assistant',
        content: `Error: ${error.message || 'Failed to get response'}`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const clearChat = () => {
    setMessages([]);
  };

  return (
    <div className="ollama-chat">
      <div className="chat-header">
        <h3>Chat with {model}</h3>
        <button onClick={clearChat} className="clear-button">
          Clear Chat
        </button>
      </div>

      <div className="chat-messages">
        {messages.length === 0 ? (
          <div className="empty-chat">
            <p>Start a conversation with your Ollama model!</p>
            <p className="hint">Type your message below and press Enter to send.</p>
          </div>
        ) : (
          messages.map((message, index) => (
            <div
              key={index}
              className={`message ${message.role === 'user' ? 'user-message' : 'assistant-message'}`}
            >
              <div className="message-header">
                <span className="message-role">
                  {message.role === 'user' ? '👤 You' : '🤖 Assistant'}
                </span>
                <span className="message-time">
                  {message.timestamp.toLocaleTimeString()}
                </span>
              </div>
              <div className="message-content">{message.content}</div>
            </div>
          ))
        )}
        {isLoading && (
          <div className="message assistant-message">
            <div className="message-header">
              <span className="message-role">🤖 Assistant</span>
            </div>
            <div className="message-content loading">
              <span className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-container">
        <textarea
          className="chat-input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Type your message here... (Press Enter to send, Shift+Enter for new line)"
          rows={3}
          disabled={isLoading}
        />
        <button
          onClick={sendMessage}
          disabled={isLoading || !input.trim()}
          className="send-button"
        >
          {isLoading ? 'Sending...' : 'Send'}
        </button>
      </div>
    </div>
  );
}

export default OllamaChat;

