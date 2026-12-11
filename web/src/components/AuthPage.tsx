import React, { useState } from 'react';
import { BookOpen, Eye, EyeOff, LockKeyhole, Mail, UserRound, ArrowRight } from 'lucide-react';
import { loginUser, registerUser, requestPasswordReset, resetPassword, type AuthUser } from '../api';

type Mode = 'login' | 'register' | 'forgot' | 'reset';
interface Props { onAuthenticated: (user: AuthUser) => void; }

export const AuthPage: React.FC<Props> = ({ onAuthenticated }) => {
  const params = new URLSearchParams(window.location.search);
  const [mode, setMode] = useState<Mode>(params.has('token') ? 'reset' : 'login');
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  const submit = async (event: React.FormEvent) => {
    event.preventDefault(); setError(''); setNotice(''); setBusy(true);
    try {
      if (mode === 'login') onAuthenticated(await loginUser(email, password));
      else if (mode === 'register') {
        if (password !== confirm) throw new Error('Passwords do not match.');
        onAuthenticated(await registerUser(name, email, password));
      } else if (mode === 'forgot') {
        setNotice(await requestPasswordReset(email));
      } else {
        if (password !== confirm) throw new Error('Passwords do not match.');
        const token = params.get('token');
        if (!token) throw new Error('Reset link is missing or invalid.');
        await resetPassword(token, password);
        setNotice('Your password has been reset. You can now sign in.');
        setMode('login'); window.history.replaceState({}, '', window.location.pathname);
      }
    } catch (err) { setError(err instanceof Error ? err.message : 'Something went wrong. Please try again.'); }
    finally { setBusy(false); }
  };

  const title = mode === 'login' ? 'Welcome back' : mode === 'register' ? 'Create your account' : mode === 'forgot' ? 'Reset your password' : 'Choose a new password';
  const subtitle = mode === 'login' ? 'Sign in to continue your research.' : mode === 'register' ? 'Create a secure workspace for your research.' : mode === 'forgot' ? 'We’ll send a secure reset link if email delivery is configured on the server.' : 'Enter and confirm your new password.';
  const passwordMode = mode === 'login' || mode === 'register' || mode === 'reset';

  return <div className="min-h-screen bg-[#F7F8FA] flex items-center justify-center px-4 py-10">
    <div className="w-full max-w-[980px] grid md:grid-cols-[1fr_1fr] bg-white border border-[#E5E7EB] rounded-3xl overflow-hidden shadow-[0_24px_80px_rgba(15,23,42,0.08)]">
      <section className="hidden md:flex flex-col justify-between bg-[#101B2D] text-white p-10 min-h-[620px]">
        <div className="flex items-center gap-3"><div className="w-10 h-10 rounded-xl bg-white/10 flex items-center justify-center"><BookOpen className="w-5 h-5"/></div><div><div className="font-semibold tracking-tight">ResearchAI</div><div className="text-xs text-slate-400">Autonomous Research Agent</div></div></div>
        <div className="max-w-sm"><p className="text-xs uppercase tracking-[0.2em] text-blue-300 font-semibold mb-4">Research with clarity</p><h1 className="text-4xl font-semibold leading-tight tracking-tight">From complex questions to evidence you can trust.</h1><p className="mt-5 text-sm leading-6 text-slate-300">Discover papers, analyse documents, organize references and build structured research reports in one workspace.</p></div>
        <p className="text-xs text-slate-400">A focused workspace for academic discovery and analysis.</p>
      </section>
      <section className="p-7 sm:p-10 md:p-12 flex flex-col justify-center">
        <div className="md:hidden flex items-center gap-2 text-[#172033] mb-8"><BookOpen className="w-5 h-5 text-blue-600"/><span className="font-semibold">ResearchAI</span></div>
        <p className="text-xs uppercase tracking-[0.16em] text-blue-600 font-semibold">Secure research workspace</p>
        <h2 className="mt-3 text-3xl font-semibold tracking-tight text-[#172033]">{title}</h2>
        <p className="mt-2 text-sm text-[#64748B]">{subtitle}</p>
        <form onSubmit={submit} className="mt-8 space-y-4">
          {mode === 'register' && <label className="block text-sm font-medium text-[#334155]">Full name<div className="mt-2 relative"><UserRound className="absolute left-3 top-3.5 w-4 h-4 text-slate-400"/><input required minLength={2} value={name} onChange={e=>setName(e.target.value)} placeholder="Your name" className="w-full rounded-xl border border-slate-200 py-3 pl-10 pr-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"/></div></label>}
          {(mode !== 'reset') && <label className="block text-sm font-medium text-[#334155]">Email address<div className="mt-2 relative"><Mail className="absolute left-3 top-3.5 w-4 h-4 text-slate-400"/><input required type="email" autoComplete="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="you@example.com" className="w-full rounded-xl border border-slate-200 py-3 pl-10 pr-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"/></div></label>}
          {passwordMode && <label className="block text-sm font-medium text-[#334155]">{mode === 'login' ? 'Password' : 'Password'}<div className="mt-2 relative"><LockKeyhole className="absolute left-3 top-3.5 w-4 h-4 text-slate-400"/><input required minLength={mode==='login'?1:10} type={showPassword?'text':'password'} autoComplete={mode==='login'?'current-password':'new-password'} value={password} onChange={e=>setPassword(e.target.value)} placeholder={mode==='login'?'Enter your password':'At least 10 characters'} className="w-full rounded-xl border border-slate-200 py-3 pl-10 pr-11 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"/><button type="button" onClick={()=>setShowPassword(v=>!v)} className="absolute right-3 top-3 text-slate-400" aria-label={showPassword?'Hide password':'Show password'}>{showPassword?<EyeOff className="w-4 h-4"/>:<Eye className="w-4 h-4"/>}</button></div></label>}
          {(mode==='register'||mode==='reset') && <label className="block text-sm font-medium text-[#334155]">Confirm password<div className="mt-2 relative"><LockKeyhole className="absolute left-3 top-3.5 w-4 h-4 text-slate-400"/><input required minLength={10} type={showPassword?'text':'password'} autoComplete="new-password" value={confirm} onChange={e=>setConfirm(e.target.value)} placeholder="Re-enter your password" className="w-full rounded-xl border border-slate-200 py-3 pl-10 pr-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"/></div></label>}
          {error && <p role="alert" className="rounded-xl bg-rose-50 border border-rose-100 p-3 text-sm text-rose-700">{error}</p>}
          {notice && <p role="status" className="rounded-xl bg-emerald-50 border border-emerald-100 p-3 text-sm text-emerald-700">{notice}</p>}
          <button disabled={busy} className="w-full flex items-center justify-center gap-2 rounded-xl bg-[#2563EB] hover:bg-[#1D4ED8] disabled:opacity-60 text-white py-3 text-sm font-semibold transition-colors">{busy?'Please wait…':mode==='login'?'Sign in':mode==='register'?'Create account':mode==='forgot'?'Send reset link':'Reset password'}{!busy&&<ArrowRight className="w-4 h-4"/>}</button>
        </form>
        <div className="mt-6 flex flex-wrap items-center justify-between gap-3 text-sm">
          {mode==='login' && <><button onClick={()=>{setMode('forgot');setError('');setNotice('');}} className="text-blue-600 hover:text-blue-700 font-medium">Forgot password?</button><button onClick={()=>{setMode('register');setError('');setNotice('');}} className="text-slate-600 hover:text-slate-900">Create account</button></>}
          {mode!=='login' && <button onClick={()=>{setMode('login');setError('');setNotice('');}} className="text-blue-600 hover:text-blue-700 font-medium">Back to sign in</button>}
        </div>
        <p className="mt-8 text-[11px] leading-5 text-slate-400">Your session is protected with an HttpOnly cookie. Never share your password or reset link.</p>
      </section>
    </div>
  </div>;
};
