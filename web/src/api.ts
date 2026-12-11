/** Typed API client using an HttpOnly authentication cookie. */
const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
async function apiFetch(input: RequestInfo | URL, init: RequestInit = {}): Promise<Response> {
  return fetch(input, { ...init, credentials: 'include' });
}
export interface AuthUser { id: string; email: string; full_name: string; created_at: string; }
async function authRequest(path: string, body?: unknown) {
  const response = await apiFetch(`${BASE_URL}/auth/${path}`, {
    method: body === undefined ? 'GET' : 'POST',
    headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = await response.json().catch(() => ({detail:'Authentication request failed'}));
  if (!response.ok) throw new Error(data.detail || 'Authentication request failed');
  return data;
}
export async function getCurrentUser(): Promise<AuthUser | null> {
  try { return (await authRequest('me')).user || null; } catch { return null; }
}
export async function loginUser(email: string, password: string): Promise<AuthUser> {
  const data = await authRequest('login',{email,password}); if(!data.user) throw new Error('Sign in failed'); return data.user;
}
export async function registerUser(full_name: string, email: string, password: string): Promise<AuthUser> {
  const data = await authRequest('register',{full_name,email,password}); if(!data.user) throw new Error('Registration failed'); return data.user;
}
export async function logoutUser(): Promise<void> { await authRequest('logout',{}); }
export async function requestPasswordReset(email: string): Promise<string> {
  const data=await authRequest('forgot-password',{email}); return data.message || 'If an account exists, reset instructions will be sent.';
}
export async function resetPassword(token: string, new_password: string): Promise<void> {
  await authRequest('reset-password',{token,new_password});
}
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
    const res = await apiFetch(`${BASE_URL}/health`);
    return res.ok;
  } catch {
    return false;
  }
}

export async function getBackendMockMode(): Promise<boolean | null> {
  try {
    const res = await apiFetch(`${BASE_URL}/health`);
    if (!res.ok) return null;
    const data = await res.json();
    return typeof data.mock_mode === "boolean" ? data.mock_mode : null;
  } catch {
    return null;
  }
}

export async function submitResearch(query: string, mock: boolean = false): Promise<ResearchSession> {
  const res = await apiFetch(`${BASE_URL}/research`, {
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
  const res = await apiFetch(`${BASE_URL}/research/${sessionId}`);
  if (!res.ok) {
    throw new Error('Session not found');
  }
  return res.json();
}

export async function listSessions(): Promise<Array<{ session_id: string; query: string; status: string }>> {
  try {
    const res = await apiFetch(`${BASE_URL}/sessions`);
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
  const res = await apiFetch(`${BASE_URL}/literature/search`, {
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
    const res = await apiFetch(`${BASE_URL}/citations`);
    if (!res.ok) return [];
    const data = await res.json();
    return data.citations || [];
  } catch {
    return [];
  }
}

export async function saveCitation(citation: Partial<Citation>): Promise<{ id: string; status: string }> {
  const res = await apiFetch(`${BASE_URL}/citations`, {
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
  const res = await apiFetch(`${BASE_URL}/citations/${citationId}`, {
    method: 'DELETE',
  });
  return res.ok;
}

export async function uploadPDF(file: File): Promise<PDFDocument> {
  const formData = new FormData();
  formData.append('file', file);
  const res = await apiFetch(`${BASE_URL}/pdf/upload`, {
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
  const res = await apiFetch(`${BASE_URL}/pdf/${docId}`);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Could not load PDF document" }));
    throw new Error(err.detail || "Could not load PDF document");
  }
  return res.json();
}

export async function listPDFDocuments(): Promise<PDFDocument[]> {
  try {
    const res = await apiFetch(`${BASE_URL}/pdf/documents`);
    if (!res.ok) return [];
    const data = await res.json();
    return data.documents || [];
  } catch {
    return [];
  }
}

export async function chatWithPDF(docId: string, message: string, mock: boolean = false): Promise<{ response: string; history: ChatMessage[] }> {
  const res = await apiFetch(`${BASE_URL}/pdf/${docId}/chat`, {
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
    const res = await apiFetch(`${BASE_URL}/pdf/${docId}/chat`);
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
  const res = await apiFetch(`${BASE_URL}/literature/review`, {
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
  const response = await apiFetch(BASE_URL + '/reproducibility/audit', {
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
