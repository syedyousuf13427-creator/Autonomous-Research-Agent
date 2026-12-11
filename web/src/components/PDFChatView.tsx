import React, { useState, useEffect } from 'react';
import {
  BookOpen,
  Upload,
  Send,
  FileText,
  Sparkles,
  Bot,
  User,
  CheckCircle2,
  RefreshCw,
  AlertTriangle,
  ChevronRight,
  Quote,
} from 'lucide-react';
import { PDFDocument, ChatMessage, uploadPDF, listPDFDocuments, getPDFDocument, chatWithPDF, getPDFChatHistory } from '../api';

interface PDFChatViewProps {
  mockMode: boolean;
  preselectedTitle?: string;
}

export const PDFChatView: React.FC<PDFChatViewProps> = ({ mockMode, preselectedTitle }) => {
  const [documents, setDocuments] = useState<PDFDocument[]>([]);
  const [activeDoc, setActiveDoc] = useState<PDFDocument | null>(null);
  const [chatHistory, setChatHistory] = useState<ChatMessage[]>([]);
  const [message, setMessage] = useState('');
  const [uploading, setUploading] = useState(false);
  const [chatLoading, setChatLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadDocs();
  }, [preselectedTitle]);

  const loadDocs = async () => {
    try {
      const docs = await listPDFDocuments();
      setDocuments(docs);
      if (docs.length > 0) {
        const matchingDoc = preselectedTitle
          ? docs.find((doc) => (doc.title || doc.filename).toLowerCase().includes(preselectedTitle.toLowerCase()))
          : undefined;
        const chosenDoc = matchingDoc || (!preselectedTitle
          ? (activeDoc ? docs.find((doc) => doc.id === activeDoc.id) : undefined) || docs[0]
          : undefined);
        if (chosenDoc) await selectDoc(chosenDoc);
      }
    } catch (e) {
      console.error(e);
    }
  };

  const selectDoc = async (doc: PDFDocument) => {
    setActiveDoc(doc);
    setError(null);
    try {
      const [fullDocument, history] = await Promise.all([
        getPDFDocument(doc.id),
        getPDFChatHistory(doc.id),
      ]);
      setActiveDoc(fullDocument);
      setChatHistory(history);
    } catch (err: any) {
      setChatHistory([]);
      setError(err.message || "Could not load the extracted document text.");
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setError(null);
    try {
      const newDoc = await uploadPDF(file);
      setDocuments(prev => [newDoc, ...prev]);
      setActiveDoc(newDoc);
      setChatHistory([]);
    } catch (err: any) {
      setError(err.message || 'Failed to upload PDF');
    } finally {
      setUploading(false);
    }
  };

  const handleSendMessage = async (textToSend?: string) => {
    const text = textToSend || message;
    if (!text.trim() || !activeDoc) return;

    const userMsg: ChatMessage = { role: 'user', content: text };
    setChatHistory(prev => [...prev, userMsg]);
    setMessage('');
    setChatLoading(true);

    try {
      const res = await chatWithPDF(activeDoc.id, text, mockMode);
      setChatHistory(res.history || [...chatHistory, userMsg, { role: 'assistant', content: res.response }]);
    } catch (err: any) {
      setError(err.message || 'Failed to get answer from paper');
    } finally {
      setChatLoading(false);
    }
  };

  const quickPrompts = [
    'Summarize the core problem and proposed contribution.',
    'What specific methodology and experimental setup was used?',
    'Extract the primary quantitative results and benchmark metrics.',
    'What limitations or threats to validity do the authors acknowledge?',
  ];

  const hasPreselectedMatch = Boolean(preselectedTitle && documents.some((doc) =>
    (doc.title || doc.filename).toLowerCase().includes(preselectedTitle.toLowerCase())
  ));

  return (
    <div className="h-[calc(100vh-8.5rem)] flex flex-col space-y-4">
      
      {/* ── HEADER ────────────────────────────────────────────────────────── */}
      <div className="flex items-center justify-between shrink-0">
        <div>
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#FD7C47]">
            <BookOpen className="w-3.5 h-3.5" />
            <span>Interactive Document Reader & Chat</span>
          </div>
          <h1 className="text-xl sm:text-2xl font-bold text-[#1C1917] dark:text-[#FAF9F8] font-serif-academic">
            Chat with PDF
          </h1>
        </div>

        {/* Upload Button */}
        <label className="flex items-center gap-2 px-4 py-2 rounded-xl bg-[#FD7C47] hover:bg-[#E86731] text-white text-xs font-semibold shadow-sm cursor-pointer transition-all hover:scale-[1.02]">
          {uploading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Upload className="w-4 h-4" />}
          <span>{uploading ? 'Parsing PDF…' : 'Upload Research Paper (PDF)'}</span>
          <input type="file" accept=".pdf" onChange={handleFileUpload} className="hidden" />
        </label>
      </div>

      {preselectedTitle && !hasPreselectedMatch && !activeDoc && (
        <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 text-amber-800 text-xs shrink-0">
          You selected “{preselectedTitle}”. No matching PDF is uploaded yet. Download the paper PDF from its publisher or repository and upload it here to read and ask questions about it.
        </div>
      )}

      {error && (
        <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center gap-2 shrink-0">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* ── SPLIT PANE WORKSPACE ─────────────────────────────────────────── */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-4 min-h-0 overflow-hidden">
        
        {/* LEFT PANE: Document Viewer & Reader (7 cols) */}
        <div className="lg:col-span-7 bg-white dark:bg-[#1A1715] rounded-2xl border border-[#E8E5E1] dark:border-[#38322D] flex flex-col overflow-hidden shadow-sm">
          
          {/* Doc Header & Selector */}
          <div className="p-3 border-b border-[#E8E5E1] dark:border-[#2C2723] bg-[#FAF9F8] dark:bg-[#171412] flex items-center justify-between gap-3">
            <div className="flex items-center gap-2 truncate">
              <FileText className="w-4 h-4 text-[#FD7C47] shrink-0" />
              <span className="text-xs font-semibold text-[#1C1917] dark:text-[#FAF9F8] truncate">
                {activeDoc ? activeDoc.title || activeDoc.filename : 'No paper loaded'}
              </span>
            </div>
            {documents.length > 1 && (
              <select
                value={activeDoc?.id}
                onChange={(e) => {
                  const d = documents.find(doc => doc.id === e.target.value);
                  if (d) selectDoc(d);
                }}
                className="text-xs bg-white dark:bg-[#1A1715] border border-[#E8E5E1] dark:border-[#38322D] rounded-lg px-2 py-1 text-[#57534E] dark:text-[#D6D3D1]"
              >
                {documents.map(d => (
                  <option key={d.id} value={d.id}>
                    {d.title || d.filename}
                  </option>
                ))}
              </select>
            )}
          </div>

          {/* Paper Body Content Viewer */}
          <div className="flex-1 p-6 overflow-y-auto space-y-6 font-serif-academic">
            {activeDoc ? (
              <div className="space-y-6">
                <div>
                  <h2 className="text-xl sm:text-2xl font-bold text-[#1C1917] dark:text-[#FAF9F8] leading-tight">
                    {activeDoc.title || activeDoc.filename}
                  </h2>
                  {activeDoc.authors && activeDoc.authors.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 mt-2 text-xs text-[#78716C]">
                      {activeDoc.authors.map((a, i) => (
                        <span key={i} className="px-2 py-0.5 rounded bg-[#F5F3F0] dark:bg-[#24201D]">
                          {a}
                        </span>
                      ))}
                    </div>
                  )}
                  <div className="text-xs text-[#A8A29E] mt-2">
                    📄 {activeDoc.page_count} pages • Uploaded {activeDoc.created_at?.slice(0, 10)}
                  </div>
                </div>

                {/* Structured Abstract */}
                <div className="p-4 rounded-xl bg-[#FAF9F8] dark:bg-[#171412] border border-[#E8E5E1] dark:border-[#2C2723]">
                  <h3 className="text-xs font-bold uppercase tracking-wider text-[#FD7C47] mb-2 font-sans">
                    Abstract
                  </h3>
                  <p className="text-sm text-[#44403C] dark:text-[#D6D3D1] leading-relaxed">
                    {activeDoc.abstract || 'Abstract text was extracted from the uploaded document.'}
                  </p>
                </div>

                <section className="space-y-3">
                  <h3 className="text-base font-bold text-[#1C1917] dark:text-[#FAF9F8] font-sans">
                    Extracted document text
                  </h3>
                  {activeDoc.full_text?.trim() ? (
                    <pre className="whitespace-pre-wrap break-words text-sm font-sans text-[#44403C] dark:text-[#D6D3D1] leading-relaxed">
                      {activeDoc.full_text}
                    </pre>
                  ) : (
                    <p className="text-sm text-[#78716C] dark:text-[#A8A29E]">
                      No selectable text was extracted from this PDF. It may be a scanned document and require OCR before its contents can be displayed or searched.
                    </p>
                  )}
                </section>
              </div>
            ) : (
              <div className="h-full flex flex-col items-center justify-center text-center p-8 text-[#A8A29E]">
                <BookOpen className="w-12 h-12 mb-3 stroke-[1.5]" />
                <div className="text-base font-semibold text-[#1C1917] dark:text-[#FAF9F8]">No Paper Loaded</div>
                <p className="text-xs max-w-sm mt-1">
                  Upload an academic PDF paper using the button above to begin sentence-level chat and automated extraction.
                </p>
              </div>
            )}
          </div>
        </div>

        {/* RIGHT PANE: Interactive AI Chat Assistant (5 cols) */}
        <div className="lg:col-span-5 bg-white dark:bg-[#1A1715] rounded-2xl border border-[#E8E5E1] dark:border-[#38322D] flex flex-col overflow-hidden shadow-sm">
          
          {/* Chat Header */}
          <div className="p-3 border-b border-[#E8E5E1] dark:border-[#2C2723] bg-[#FAF9F8] dark:bg-[#171412] flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-[#FD7C47]" />
              <span className="text-xs font-semibold text-[#1C1917] dark:text-[#FAF9F8]">
                Paper Q&A Assistant
              </span>
            </div>
            <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded bg-emerald-100 text-emerald-700">
              {mockMode ? 'Mock retrieval' : 'AI response'}
            </span>
          </div>

          {/* Quick Prompt Chips */}
          <div className="p-2.5 bg-[#FCFCFB] dark:bg-[#12100E] border-b border-[#E8E5E1] dark:border-[#2C2723] flex flex-wrap gap-1.5">
            {quickPrompts.slice(0, 3).map((prompt, idx) => (
              <button
                key={idx}
                onClick={() => handleSendMessage(prompt)}
                disabled={chatLoading || !activeDoc}
                className="text-[11px] text-[#57534E] dark:text-[#D6D3D1] hover:text-[#FD7C47] hover:bg-[#FD7C47]/10 px-2 py-1 rounded-lg border border-[#E8E5E1] dark:border-[#38322D] transition-colors truncate max-w-[200px]"
              >
                {prompt}
              </button>
            ))}
          </div>

          {/* Message Stream */}
          <div className="flex-1 p-4 overflow-y-auto space-y-3 text-xs">
            {chatHistory.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-center p-6 text-[#A8A29E]">
                <Bot className="w-8 h-8 text-[#FD7C47] mb-2" />
                <div className="font-semibold text-sm text-[#1C1917] dark:text-[#FAF9F8]">Ask this Paper Anything</div>
                <p className="text-[11px] mt-1">
                  Answers use extracted document text. Mock mode displays retrieved passages rather than generating an AI answer.
                </p>
              </div>
            ) : (
              chatHistory.map((msg, i) => (
                <div
                  key={i}
                  className={`flex gap-2.5 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  {msg.role === 'assistant' && (
                    <div className="w-6 h-6 rounded-lg bg-[#FD7C47]/10 text-[#FD7C47] flex items-center justify-center shrink-0 mt-0.5">
                      <Sparkles className="w-3.5 h-3.5" />
                    </div>
                  )}

                  <div
                    className={`max-w-[85%] p-3 rounded-xl leading-relaxed ${
                      msg.role === 'user'
                        ? 'bg-[#FD7C47] text-white rounded-br-none'
                        : 'bg-[#F5F3F0] dark:bg-[#24201D] text-[#1C1917] dark:text-[#FAF9F8] rounded-bl-none border border-[#E8E5E1] dark:border-[#38322D]'
                    }`}
                  >
                    <p className="whitespace-pre-wrap">{msg.content}</p>
                  </div>

                  {msg.role === 'user' && (
                    <div className="w-6 h-6 rounded-lg bg-gray-200 dark:bg-gray-800 text-gray-600 flex items-center justify-center shrink-0 mt-0.5">
                      <User className="w-3.5 h-3.5" />
                    </div>
                  )}
                </div>
              ))
            )}
            {chatLoading && (
              <div className="flex items-center gap-2 text-[#FD7C47] text-xs p-2">
                <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                <span>Reading document passages…</span>
              </div>
            )}
          </div>

          {/* Chat Input Box */}
          <div className="p-3 border-t border-[#E8E5E1] dark:border-[#2C2723] bg-[#FCFCFB] dark:bg-[#12100E]">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleSendMessage();
              }}
              className="flex gap-2"
            >
              <input
                type="text"
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                placeholder={activeDoc ? "Ask a question about this paper…" : "Load a paper first…"}
                disabled={!activeDoc || chatLoading}
                className="flex-1 px-3 py-2 text-xs rounded-xl border border-[#E8E5E1] dark:border-[#38322D] bg-white dark:bg-[#1A1715] text-[#1C1917] dark:text-[#FAF9F8] focus:outline-none focus:border-[#FD7C47]"
              />
              <button
                type="submit"
                disabled={!activeDoc || chatLoading || !message.trim()}
                className="px-3 py-2 rounded-xl bg-[#FD7C47] hover:bg-[#E86731] disabled:opacity-40 text-white transition-colors"
              >
                <Send className="w-3.5 h-3.5" />
              </button>
            </form>
          </div>

        </div>

      </div>

    </div>
  );
};
