/**
 * web/src/api.ts
 * Type-safe API client for Autonomous Research Agent FastAPI backend.
 */

const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface ResearchSession {
  session_id: string;
  query: string;
  status: string;
  message?: string;
  report_md: string;
  subtasks: string[];
  source_urls: string[];
  evidence: Array<{
    id: string;
    claim: string;
    snippet: string;
    source_url: string;
    source_title: string;
    verified: boolean;
    verification_label?: string;
    contradiction?: boolean;
    confidence?: number;
  }>;
  gaps: string[];
  contradictions: Array<{
    claim_a: string;
    claim_b: string;
    source_a: string;
    source_b: string;
    resolution?: string;
  }>;
  created_at?: string;
}

export interface Paper {
  title: string;
  authors: string[];
  abstract: string;
  venue?: string;
  year?: number;
  doi?: string;
  arxiv_id?: string;
  url: string;
  citation_count?: number;
  source: string;
  relevance_score?: number;
}

export interface Citation {
  id: string;
  title: string;
  authors: string[];
  abstract?: string;
  venue?: string;
  year?: number;
  doi?: string;
  arxiv_id?: string;
  url?: string;
  citation_key?: string;
  tags?: string[];
  notes?: string;
  source?: string;
  created_at?: string;
}

export interface PDFDocument {
  id: string;
  filename: string;
  file_size?: number;
  title?: string;
  authors?: string[];
  abstract?: string;
  page_count: number;
  created_at?: string;
  full_text?: string;
}

export interface ChatMessage {
  id?: number;
  role: 'user' | 'assistant';
  content: string;
  created_at?: string;
}

// ---------------------------------------------------------------------------
// Backend API Requests
// ---------------------------------------------------------------------------

export async function checkBackendHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${BASE_URL}/health`);
    return res.ok;
  } catch {
    return false;
  }
}

export async function getBackendMockMode(): Promise<boolean | null> {
  try {
    const res = await fetch(`${BASE_URL}/health`);
    if (!res.ok) return null;
    const data = await res.json();
    return typeof data.mock_mode === "boolean" ? data.mock_mode : null;
  } catch {
    return null;
  }
}

export async function submitResearch(query: string, mock: boolean = false): Promise<ResearchSession> {
  const res = await fetch(`${BASE_URL}/research`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, mock }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Research failed' }));
    throw new Error(err.detail || 'Research request failed');
  }
  return res.json();
}

export async function getSession(sessionId: string): Promise<ResearchSession> {
  const res = await fetch(`${BASE_URL}/research/${sessionId}`);
  if (!res.ok) {
    throw new Error('Session not found');
  }
  return res.json();
}

export async function listSessions(): Promise<Array<{ session_id: string; query: string; status: string }>> {
  try {
    const res = await fetch(`${BASE_URL}/sessions`);
    if (!res.ok) return [];
    const data = await res.json();
    return data.sessions || [];
  } catch {
    return [];
  }
}

export async function searchLiterature(
  query: string,
  sources?: string[],
  limit: number = 15,
  mock: boolean = false
): Promise<Paper[]> {
  const res = await fetch(`${BASE_URL}/literature/search`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, sources, limit, mock }),
  });
  if (!res.ok) {
    throw new Error('Literature search failed');
  }
  const data = await res.json();
  return data.papers || [];
}

export async function getCitations(): Promise<Citation[]> {
  try {
    const res = await fetch(`${BASE_URL}/citations`);
    if (!res.ok) return [];
    const data = await res.json();
    return data.citations || [];
  } catch {
    return [];
  }
}

export async function saveCitation(citation: Partial<Citation>): Promise<{ id: string; status: string }> {
  const res = await fetch(`${BASE_URL}/citations`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(citation),
  });
  if (!res.ok) {
    throw new Error('Failed to save citation');
  }
  return res.json();
}

export async function deleteCitation(citationId: string): Promise<boolean> {
  const res = await fetch(`${BASE_URL}/citations/${citationId}`, {
    method: 'DELETE',
  });
  return res.ok;
}

export async function uploadPDF(file: File): Promise<PDFDocument> {
  const formData = new FormData();
  formData.append('file', file);
  const res = await fetch(`${BASE_URL}/pdf/upload`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'PDF upload failed' }));
    throw new Error(err.detail || 'PDF processing failed');
  }
  return res.json();
}

export async function getPDFDocument(docId: string): Promise<PDFDocument> {
  const res = await fetch(`${BASE_URL}/pdf/${docId}`);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Could not load PDF document" }));
    throw new Error(err.detail || "Could not load PDF document");
  }
  return res.json();
}

export async function listPDFDocuments(): Promise<PDFDocument[]> {
  try {
    const res = await fetch(`${BASE_URL}/pdf/documents`);
    if (!res.ok) return [];
    const data = await res.json();
    return data.documents || [];
  } catch {
    return [];
  }
}

export async function chatWithPDF(docId: string, message: string, mock: boolean = false): Promise<{ response: string; history: ChatMessage[] }> {
  const res = await fetch(`${BASE_URL}/pdf/${docId}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, mock }),
  });
  if (!res.ok) {
    throw new Error('Failed to chat with PDF');
  }
  return res.json();
}

export async function getPDFChatHistory(docId: string): Promise<ChatMessage[]> {
  try {
    const res = await fetch(`${BASE_URL}/pdf/${docId}/chat`);
    if (!res.ok) return [];
    const data = await res.json();
    return data.history || [];
  } catch {
    return [];
  }
}

export async function generateLiteratureReview(
  topic: string,
  papers: Array<{ title: string; authors?: string[]; year?: number; abstract: string }>,
  style: string = 'thematic',
  mock: boolean = false
): Promise<{ topic: string; review_md: string }> {
  const res = await fetch(`${BASE_URL}/literature/review`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ topic, papers, style, mock }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Failed to generate review' }));
    throw new Error(err.detail || 'Review synthesis failed');
  }
  return res.json();
}


export type ReproducibilityStatus = 'matched' | 'conflict' | 'missing_in_repo' | 'needs_review';

export interface ReproducibilityValue {
  value: string;
  excerpt: string;
}

export interface ReproducibilityFinding {
  field: string;
  label: string;
  status: ReproducibilityStatus;
  explanation: string;
  paper_values: ReproducibilityValue[];
  repository_values: ReproducibilityValue[];
}

export interface ReproducibilityAudit {
  audit_id: string;
  audit_type: string;
  execution_performed: boolean;
  paper_signal_count: number;
  paper: { document_id: string; title: string; filename?: string };
  repository: {
    name: string;
    description: string;
    default_branch: string;
    url: string;
    html_url: string;
  };
  inspected_files: string[];
  tree_truncated: boolean;
  summary: {
    matched: number;
    conflict: number;
    missing_in_repo: number;
    needs_review: number;
  };
  findings: ReproducibilityFinding[];
  limitations: string[];
}

export async function runReproducibilityAudit(
  documentId: string,
  repositoryUrl: string
): Promise<ReproducibilityAudit> {
  const response = await fetch(BASE_URL + '/reproducibility/audit', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ document_id: documentId, repository_url: repositoryUrl }),
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Reproducibility audit failed' }));
    throw new Error(error.detail || 'Reproducibility audit failed');
  }
  return response.json();
}
