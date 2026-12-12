import React, { useState, useEffect, useRef } from 'react';
import { 
  Bot, 
  Send, 
  X, 
  Minus, 
  Maximize2, 
  Sparkles, 
  Loader2, 
  Download, 
  Calendar, 
  Clock, 
  CheckCircle2, 
  AlertTriangle, 
  ShieldAlert, 
  Mail, 
  FileSpreadsheet, 
  FileText,
  User,
  ArrowRight,
  RefreshCw,
  MessageSquare
} from 'lucide-react';
import { chatbotApi, exportApi } from '../../services/api';
import { useAuth } from '../../context/AuthContext';

export const ChatbotWidget = ({ onOpenEmailSettings }) => {
  const { user, activeRole } = useAuth();
  const [isOpen, setIsOpen] = useState(false);
  const [isMinimized, setIsMinimized] = useState(false);
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [loading, setLoading] = useState(false);
  const [suggestions, setSuggestions] = useState([]);
  const messagesEndRef = useRef(null);

  // Auto-scroll to bottom of messages
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  // Load initial welcome and suggestions when role changes or chat opens
  useEffect(() => {
    initChatbot();
  }, [activeRole, user]);

  const initChatbot = async () => {
    try {
      const res = await chatbotApi.getSuggestions();
      const initialSuggestions = res.data.suggestions || [];
      setSuggestions(initialSuggestions);

      // Restore session history or set welcome message
      const sessionKey = `chatbot_history_${activeRole}`;
      const saved = sessionStorage.getItem(sessionKey);
      if (saved) {
        try {
          setMessages(JSON.parse(saved));
          return;
        } catch (e) {}
      }

      const welcomeMsg = {
        id: 'welcome',
        sender: 'bot',
        text: res.data.welcome || `Hello! I am your AI Timetable Assistant for the ${activeRole} portal. How can I help you today?`,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        cards: []
      };
      setMessages([welcomeMsg]);
    } catch (err) {
      console.warn("Chatbot suggestions error:", err);
      setMessages([{
        id: 'welcome',
        sender: 'bot',
        text: `Hello! I am your AI Timetable Assistant for the ${activeRole} portal. Ask me about your timetable, scheduling, or notifications!`,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }]);
    }
  };

  const saveHistory = (newMsgs) => {
    setMessages(newMsgs);
    sessionStorage.setItem(`chatbot_history_${activeRole}`, JSON.stringify(newMsgs));
  };

  const handleSendMessage = async (msgText = null, confirmationAction = null) => {
    const textToSend = msgText || inputText;
    if (!textToSend.trim() && !confirmationAction) return;

    const userMsg = {
      id: `user_${Date.now()}`,
      sender: 'user',
      text: textToSend,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    const updated = [...messages, userMsg];
    saveHistory(updated);
    setInputText('');
    setLoading(true);

    try {
      const res = await chatbotApi.sendMessage(textToSend, confirmationAction);
      const data = res.data;

      const botMsg = {
        id: `bot_${Date.now()}`,
        sender: 'bot',
        text: data.response,
        intent: data.intent,
        cards: data.cards || [],
        quick_replies: data.quick_replies || [],
        requires_confirmation: data.requires_confirmation || false,
        pending_action: data.pending_action || null,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };

      saveHistory([...updated, botMsg]);
      if (data.quick_replies && data.quick_replies.length > 0) {
        setSuggestions(data.quick_replies);
      }
    } catch (err) {
      const errorMsg = {
        id: `bot_err_${Date.now()}`,
        sender: 'bot',
        text: err.response?.data?.detail || "Sorry, I could not process your request. Please check your connection or query.",
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      saveHistory([...updated, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const handleActionClick = async (action, param) => {
    if (action === 'open_email_settings') {
      if (onOpenEmailSettings) onOpenEmailSettings();
      return;
    }
    if (action.startsWith('confirm_generate') || action.startsWith('confirm_publish')) {
      await handleSendMessage("Confirming action...", action);
      return;
    }
  };

  const handleDownload = async (format, url) => {
    try {
      let params = {};
      if (url.includes('faculty_id=')) {
        params.faculty_id = url.split('faculty_id=')[1].split('&')[0];
      }
      if (url.includes('class_id=')) {
        params.class_id = url.split('class_id=')[1].split('&')[0];
      }
      await exportApi.triggerDownload(format, params, `${activeRole}_timetable`);
    } catch (err) {
      console.error("Export download failed:", err);
      window.open(url, '_blank');
    }
  };

  const clearHistory = () => {
    sessionStorage.removeItem(`chatbot_history_${activeRole}`);
    initChatbot();
  };

  const getRoleHeaderBadge = () => {
    if (activeRole === 'admin') {
      return {
        label: 'Admin AI Copilot',
        color: 'from-blue-600 to-indigo-600',
        badge: 'bg-purple-500/20 text-purple-300 border-purple-500/30'
      };
    }
    if (activeRole === 'faculty') {
      return {
        label: 'Faculty AI Assistant',
        color: 'from-blue-600 to-sky-600',
        badge: 'bg-sky-500/20 text-sky-300 border-sky-500/30'
      };
    }
    return {
      label: 'Student AI Guide',
      color: 'from-emerald-600 to-teal-600',
      badge: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30'
    };
  };

  const roleInfo = getRoleHeaderBadge();

  return (
    <div className="fixed bottom-6 right-6 z-50 select-none font-sans">
      
      {/* Floating Trigger Button */}
      {!isOpen && (
        <button
          onClick={() => {
            setIsOpen(true);
            setIsMinimized(false);
          }}
          className={`relative group p-3.5 rounded-full bg-gradient-to-r ${roleInfo.color} text-white shadow-xl hover:shadow-2xl hover:scale-105 transition-all duration-300 flex items-center justify-center`}
          title="Open AI Timetable Assistant"
        >
          <div className="absolute -top-1 -right-1 w-3.5 h-3.5 rounded-full bg-emerald-400 border-2 border-[#0a1526] animate-pulse" />
          <Bot className="w-6 h-6 animate-wiggle" />
          <span className="hidden group-hover:inline-block ml-2 pr-1 text-xs font-semibold whitespace-nowrap">
            Ask AI Assistant
          </span>
        </button>
      )}

      {/* Chat Window Panel */}
      {isOpen && (
        <div 
          className={`bg-[#0a1526] border border-slate-800 text-slate-200 rounded-2xl shadow-2xl overflow-hidden flex flex-col transition-all duration-300 ${
            isMinimized 
              ? 'w-72 h-14' 
              : 'w-[92vw] sm:w-[420px] md:w-[460px] h-[580px] max-h-[85vh]'
          }`}
        >
          {/* Header Bar */}
          <div className={`px-4 py-3 bg-gradient-to-r ${roleInfo.color} flex items-center justify-between text-white flex-shrink-0 cursor-pointer`}
               onClick={() => isMinimized && setIsMinimized(false)}>
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-lg bg-white/20 backdrop-blur-md flex items-center justify-center font-bold">
                <Bot className="w-5 h-5 text-white" />
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <h3 className="text-xs font-bold tracking-wide">{roleInfo.label}</h3>
                  <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping inline-block" />
                </div>
                {!isMinimized && (
                  <p className="text-[10px] text-white/80 font-mono">NEP 2020 Intelligent Scheduler</p>
                )}
              </div>
            </div>

            <div className="flex items-center gap-1.5" onClick={(e) => e.stopPropagation()}>
              <button
                onClick={clearHistory}
                title="Reset Conversation"
                className="p-1 rounded-md hover:bg-white/20 text-white/80 hover:text-white transition-colors"
              >
                <RefreshCw className="w-3.5 h-3.5" />
              </button>
              <button
                onClick={() => setIsMinimized(!isMinimized)}
                title={isMinimized ? "Expand" : "Minimize"}
                className="p-1 rounded-md hover:bg-white/20 text-white/80 hover:text-white transition-colors"
              >
                <Minus className="w-3.5 h-3.5" />
              </button>
              <button
                onClick={() => setIsOpen(false)}
                title="Close"
                className="p-1 rounded-md hover:bg-white/20 text-white/80 hover:text-white transition-colors"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>

          {/* Chat Body (Hidden when minimized) */}
          {!isMinimized && (
            <>
              {/* Message List */}
              <div className="flex-1 overflow-y-auto p-4 space-y-3.5 text-xs bg-[#070f1c]/90">
                {messages.map((msg) => (
                  <div
                    key={msg.id}
                    className={`flex flex-col ${msg.sender === 'user' ? 'items-end' : 'items-start'}`}
                  >
                    <div
                      className={`max-w-[85%] rounded-2xl px-3.5 py-2.5 leading-relaxed shadow-sm ${
                        msg.sender === 'user'
                          ? 'bg-blue-600 text-white rounded-br-none'
                          : 'bg-[#111f38] text-slate-200 border border-slate-700/60 rounded-bl-none'
                      }`}
                    >
                      {/* Formatted Text Content */}
                      <div className="whitespace-pre-line text-xs font-normal">
                        {msg.text}
                      </div>

                      {/* Dynamic Structured Cards */}
                      {msg.cards && msg.cards.length > 0 && (
                        <div className="mt-2.5 space-y-2">
                          {msg.cards.map((card, cIdx) => (
                            <div 
                              key={cIdx}
                              className="p-2.5 rounded-xl bg-[#081224] border border-slate-700 text-xs space-y-1.5"
                            >
                              <div className="font-semibold text-blue-300 flex items-center justify-between">
                                <span>{card.title}</span>
                                {card.status && (
                                  <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-500/20 text-blue-400">
                                    {card.status}
                                  </span>
                                )}
                              </div>

                              {/* Timetable Slot List */}
                              {card.type === 'timetable' && card.entries && (
                                <div className="space-y-1 mt-1 font-mono text-[11px]">
                                  {card.entries.map((entry, eIdx) => (
                                    <div key={eIdx} className="flex justify-between p-1 rounded bg-slate-900/60 border border-slate-800">
                                      <span className="text-amber-400 font-bold">P{entry.period}</span>
                                      <span className="text-white truncate max-w-[120px]">{entry.subject}</span>
                                      <span className="text-slate-400">{entry.room || entry.class}</span>
                                    </div>
                                  ))}
                                </div>
                              )}

                              {/* Download Buttons Card */}
                              {card.type === 'download' && (
                                <div className="flex gap-2 pt-1">
                                  {card.pdf_url && (
                                    <button
                                      onClick={() => handleDownload('pdf', card.pdf_url)}
                                      className="flex-1 py-1.5 px-2.5 bg-rose-600 hover:bg-rose-500 text-white rounded-lg font-semibold flex items-center justify-center gap-1.5 text-[11px] transition-colors"
                                    >
                                      <FileText className="w-3.5 h-3.5" /> PDF Schedule
                                    </button>
                                  )}
                                  {card.excel_url && (
                                    <button
                                      onClick={() => handleDownload('excel', card.excel_url)}
                                      className="flex-1 py-1.5 px-2.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg font-semibold flex items-center justify-center gap-1.5 text-[11px] transition-colors"
                                    >
                                      <FileSpreadsheet className="w-3.5 h-3.5" /> Excel (.xlsx)
                                    </button>
                                  )}
                                </div>
                              )}

                              {/* Action Modal Trigger (e.g. Email Settings) */}
                              {card.type === 'action_modal' && card.action === 'open_email_settings' && (
                                <button
                                  onClick={() => handleActionClick('open_email_settings')}
                                  className="w-full mt-1 py-1.5 px-3 bg-blue-600 hover:bg-blue-500 text-white rounded-lg font-semibold flex items-center justify-center gap-1.5 text-[11px] transition-colors"
                                >
                                  <Mail className="w-3.5 h-3.5" /> Open Email Settings Panel
                                </button>
                              )}

                              {/* Action Confirmation Card (for Generate / Publish) */}
                              {card.type === 'action_confirmation' && (
                                <div className="pt-1 flex gap-2">
                                  <button
                                    onClick={() => handleActionClick(card.action)}
                                    className="flex-1 py-1.5 px-2.5 bg-blue-600 hover:bg-blue-500 text-white rounded-lg font-bold flex items-center justify-center gap-1 text-[11px] transition-colors"
                                  >
                                    <CheckCircle2 className="w-3.5 h-3.5" /> Confirm Execution
                                  </button>
                                  <button
                                    onClick={() => handleSendMessage("Cancelled action.")}
                                    className="py-1.5 px-2.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg font-medium text-[11px] transition-colors"
                                  >
                                    Cancel
                                  </button>
                                </div>
                              )}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                    <span className="text-[10px] text-slate-500 mt-1 px-1">
                      {msg.timestamp}
                    </span>
                  </div>
                ))}

                {/* Loading indicator */}
                {loading && (
                  <div className="flex items-center gap-2 text-slate-400 text-xs py-1">
                    <Loader2 className="w-4 h-4 animate-spin text-blue-400" />
                    <span>Analyzing timetable constraints & database...</span>
                  </div>
                )}
                <div ref={messagesEndRef} />
              </div>

              {/* Quick Action Suggestions Chips */}
              {suggestions.length > 0 && (
                <div className="px-3 py-2 bg-[#091322] border-t border-slate-800/80 flex items-center gap-1.5 overflow-x-auto no-scrollbar">
                  {suggestions.slice(0, 5).map((sug, sIdx) => (
                    <button
                      key={sIdx}
                      onClick={() => handleSendMessage(sug)}
                      disabled={loading}
                      className="px-2.5 py-1 rounded-full bg-[#111f38] hover:bg-blue-600/30 text-blue-300 border border-blue-500/30 text-[11px] whitespace-nowrap font-medium transition-all hover:border-blue-400 disabled:opacity-50"
                    >
                      {sug}
                    </button>
                  ))}
                </div>
              )}

              {/* Message Input Box */}
              <div className="p-3 bg-[#0a1526] border-t border-slate-800">
                <form 
                  onSubmit={(e) => {
                    e.preventDefault();
                    handleSendMessage();
                  }}
                  className="flex items-center gap-2"
                >
                  <input
                    type="text"
                    value={inputText}
                    onChange={(e) => setInputText(e.target.value)}
                    placeholder={
                      activeRole === 'admin'
                        ? "Check status, conflicts, leaves, generate..."
                        : activeRole === 'faculty'
                        ? "Today's classes, apply for leave, downloads..."
                        : "Today's timetable, weekly schedule, classrooms..."
                    }
                    disabled={loading}
                    className="flex-1 bg-[#070e1c] border border-slate-700/80 rounded-xl px-3.5 py-2 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors disabled:opacity-50"
                  />
                  <button
                    type="submit"
                    disabled={!inputText.trim() || loading}
                    className="p-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-semibold transition-colors disabled:opacity-40 disabled:hover:bg-blue-600 flex-shrink-0"
                    title="Send Message"
                  >
                    <Send className="w-4 h-4" />
                  </button>
                </form>
              </div>
            </>
          )}

        </div>
      )}

    </div>
  );
};
