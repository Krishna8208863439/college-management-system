/**
 * AI Chatbot page — text chat, voice input/output, suggestions.
 */
import { useState, useRef, useEffect } from 'react';
import { Send, Mic, MicOff, Volume2, VolumeX, Trash2, Bot, User } from 'lucide-react';
import toast from 'react-hot-toast';
import { chatbotService } from '@/services/api';
import DashboardLayout from '@/components/layout/DashboardLayout';
import type { ChatMessage } from '@/types';

const WELCOME_MESSAGE: ChatMessage = {
  role: 'assistant',
  content: "👋 Hi! I'm the AI College Assistant. I can help you with admissions, courses, fees, examination schedules, placements, library, hostel, and much more. How can I assist you today?",
  timestamp: new Date().toISOString(),
};

export default function ChatbotPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([WELCOME_MESSAGE]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | undefined>();
  const [isRecording, setIsRecording] = useState(false);
  const [voiceEnabled, setVoiceEnabled] = useState(false);
  const [suggestions, setSuggestions] = useState<string[]>([
    'What courses are offered?',
    'Tell me about admissions',
    'What is the fee structure?',
    'Placement statistics?',
  ]);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const audioRef = useRef<HTMLAudioElement>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async (text: string) => {
    if (!text.trim() || isLoading) return;

    const userMsg: ChatMessage = {
      role: 'user',
      content: text,
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setIsLoading(true);
    setSuggestions([]);

    try {
      const res = await chatbotService.chat({
        message: text,
        session_id: sessionId,
        voice_response: voiceEnabled,
      });
      const data = res.data;

      setSessionId(data.session_id);

      const assistantMsg: ChatMessage = {
        role: 'assistant',
        content: data.response,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, assistantMsg]);
      setSuggestions(data.suggestions ?? []);

      // Play voice response if available
      if (voiceEnabled && data.voice_b64 && audioRef.current) {
        const audioSrc = `data:audio/mp3;base64,${data.voice_b64}`;
        audioRef.current.src = audioSrc;
        audioRef.current.play().catch(() => {});
      }
    } catch {
      const errorMsg: ChatMessage = {
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setIsLoading(false);
    }
  };

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      chunksRef.current = [];
      recorder.ondataavailable = (e) => chunksRef.current.push(e.data);
      recorder.onstop = async () => {
        const blob = new Blob(chunksRef.current, { type: 'audio/wav' });
        stream.getTracks().forEach((t) => t.stop());
        try {
          const res = await chatbotService.voiceInput(blob);
          const { transcript, response } = res.data;
          if (transcript) {
            setMessages((prev) => [...prev,
              { role: 'user', content: `🎤 ${transcript}`, timestamp: new Date().toISOString() },
              { role: 'assistant', content: response, timestamp: new Date().toISOString() },
            ]);
          }
        } catch {
          toast.error('Voice recognition failed. Please try again.');
        }
      };
      mediaRecorderRef.current = recorder;
      recorder.start();
      setIsRecording(true);
    } catch {
      toast.error('Microphone access denied.');
    }
  };

  const stopRecording = () => {
    mediaRecorderRef.current?.stop();
    setIsRecording(false);
  };

  const clearChat = async () => {
    if (sessionId) {
      await chatbotService.clearSession(sessionId).catch(() => {});
    }
    setMessages([WELCOME_MESSAGE]);
    setSessionId(undefined);
    setSuggestions(['What courses are offered?', 'Tell me about admissions', 'Fee structure?']);
  };

  return (
    <DashboardLayout title="AI College Chatbot">
      <div className="mx-auto flex h-[calc(100vh-10rem)] max-w-3xl flex-col rounded-2xl bg-white shadow-card overflow-hidden">
        {/* Chat Header */}
        <div className="flex items-center justify-between border-b border-gray-100 bg-gradient-to-r from-primary-600 to-accent-500 px-5 py-4 text-white">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-full bg-white/20">
              <Bot size={22} />
            </div>
            <div>
              <p className="font-semibold">College AI Assistant</p>
              <div className="flex items-center gap-1.5">
                <span className="h-2 w-2 rounded-full bg-green-400" />
                <span className="text-xs text-blue-100">Online • Ready to help</span>
              </div>
            </div>
          </div>
          <div className="flex gap-2">
            <button
              onClick={() => setVoiceEnabled(!voiceEnabled)}
              className={`rounded-lg p-2 transition ${voiceEnabled ? 'bg-white/30' : 'hover:bg-white/20'}`}
              title={voiceEnabled ? 'Disable voice' : 'Enable voice'}
            >
              {voiceEnabled ? <Volume2 size={18} /> : <VolumeX size={18} />}
            </button>
            <button
              onClick={clearChat}
              className="rounded-lg p-2 hover:bg-white/20 transition"
              title="Clear chat"
            >
              <Trash2 size={18} />
            </button>
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-5 space-y-4">
          {messages.map((msg, idx) => (
            <div
              key={idx}
              className={`flex gap-3 ${msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}
            >
              <div className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-white
                ${msg.role === 'user' ? 'bg-primary-600' : 'bg-gradient-to-br from-purple-500 to-primary-600'}`}>
                {msg.role === 'user' ? <User size={16} /> : <Bot size={16} />}
              </div>
              <div
                className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed
                  ${msg.role === 'user'
                    ? 'rounded-tr-sm bg-primary-600 text-white'
                    : 'rounded-tl-sm bg-gray-100 text-gray-800'
                  }`}
              >
                {msg.content}
                <p className={`mt-1 text-xs ${msg.role === 'user' ? 'text-blue-200' : 'text-gray-400'}`}>
                  {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </p>
              </div>
            </div>
          ))}

          {isLoading && (
            <div className="flex gap-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-gradient-to-br from-purple-500 to-primary-600 text-white">
                <Bot size={16} />
              </div>
              <div className="rounded-2xl rounded-tl-sm bg-gray-100 px-4 py-3">
                <div className="flex gap-1">
                  {[0, 1, 2].map((i) => (
                    <div
                      key={i}
                      className="h-2 w-2 animate-bounce rounded-full bg-gray-400"
                      style={{ animationDelay: `${i * 0.15}s` }}
                    />
                  ))}
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Suggestions */}
        {suggestions.length > 0 && !isLoading && (
          <div className="border-t border-gray-100 px-5 py-3">
            <p className="mb-2 text-xs font-medium text-gray-400">Suggested questions</p>
            <div className="flex flex-wrap gap-2">
              {suggestions.map((s) => (
                <button
                  key={s}
                  onClick={() => sendMessage(s)}
                  className="rounded-full border border-primary-200 bg-primary-50 px-3 py-1 text-xs text-primary-700 hover:bg-primary-100 transition"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Input Bar */}
        <div className="border-t border-gray-200 p-4">
          <div className="flex items-center gap-3">
            <button
              onClick={isRecording ? stopRecording : startRecording}
              className={`rounded-xl p-3 transition ${
                isRecording
                  ? 'bg-red-100 text-red-600 animate-pulse2'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
              title={isRecording ? 'Stop recording' : 'Voice input'}
            >
              {isRecording ? <MicOff size={18} /> : <Mic size={18} />}
            </button>
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && sendMessage(input)}
              placeholder="Ask me anything about the college..."
              className="flex-1 rounded-xl border border-gray-200 px-4 py-3 text-sm focus:border-primary-400 focus:outline-none focus:ring-2 focus:ring-primary-100"
              disabled={isLoading}
            />
            <button
              onClick={() => sendMessage(input)}
              disabled={!input.trim() || isLoading}
              className="rounded-xl bg-primary-600 p-3 text-white transition hover:bg-primary-700 disabled:opacity-40"
            >
              <Send size={18} />
            </button>
          </div>
          {isRecording && (
            <p className="mt-2 text-center text-xs text-red-500 animate-pulse">
              🎤 Recording... Click the mic to stop
            </p>
          )}
        </div>
      </div>

      {/* Hidden audio element for voice response */}
      <audio ref={audioRef} className="hidden" />
    </DashboardLayout>
  );
}
