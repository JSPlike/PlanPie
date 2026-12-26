// src/pages/Auth/VerifyEmail.tsx
import React, { useState, useEffect, useRef } from 'react';
import { useNavigate, useSearchParams, Link } from 'react-router-dom';
import { authAPI } from '../../services/api';
import './VerifyEmail.css';

const VerifyEmail: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const token = searchParams.get('token');
  const emailParam = searchParams.get('email');
  
  const [status, setStatus] = useState<'loading' | 'success' | 'error' | 'waiting'>(
    token ? 'loading' : 'waiting'
  );
  const [message, setMessage] = useState<string>('');
  const [email, setEmail] = useState<string>(emailParam || '');
  const [resending, setResending] = useState<boolean>(false);

  // 토큰은 1회용이므로 StrictMode의 effect 이중 실행 시 중복 요청을 막는다
  const requestedToken = useRef<string | null>(null);

  useEffect(() => {
    if (token) {
      if (requestedToken.current === token) return;
      requestedToken.current = token;
      verifyEmail(token);
    } else if (emailParam) {
      setStatus('waiting');
      setMessage('이메일을 확인하여 인증을 완료해주세요.');
    } else {
      setStatus('waiting');
      setMessage('이메일 인증을 진행해주세요.');
    }
  }, [token, emailParam]);

  const verifyEmail = async (token: string) => {
    try {
      const response = await authAPI.verifyEmail(token);
      setStatus('success');
      setMessage(response.data.message);
      
      // 3초 후 로그인 페이지로 리다이렉트
      setTimeout(() => {
        navigate('/login');
      }, 3000);
    } catch (error: any) {
      setStatus('error');
      setMessage(error.response?.data?.error || '이메일 인증에 실패했습니다.');
    }
  };

  const handleResend = async () => {
    if (!email) {
      alert('이메일을 입력해주세요.');
      return;
    }

    setResending(true);
    try {
      const response = await authAPI.resendVerificationEmail(email);
      alert(response.data.message);
    } catch (error: any) {
      alert(error.response?.data?.error || '인증 이메일 재발송에 실패했습니다.');
    } finally {
      setResending(false);
    }
  };

  return (
    <div className="verify-email-container">
      <div className="verify-email-card">
        {status === 'waiting' && (
          <>
            <div className="verify-icon waiting">
              <svg width="64" height="64" viewBox="0 0 24 24" fill="none">
                <path d="M3 8L12 13L21 8M3 8V16C3 17.1 3.9 18 5 18H19C20.1 18 21 17.1 21 16V8M3 8L12 3L21 8" stroke="currentColor" strokeWidth="2"/>
              </svg>
            </div>
            <h2>이메일을 확인해주세요</h2>
            <p>{message || '회원가입 시 입력하신 이메일로 인증 링크를 발송했습니다.'}</p>
            <p style={{ fontSize: '14px', color: '#94a3b8', marginTop: '16px' }}>
              이메일을 받지 못하셨나요?
            </p>
            
            <div className="resend-section">
              <div className="resend-form">
                <input
                  type="email"
                  placeholder="이메일 주소"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="resend-input"
                />
                <button
                  onClick={handleResend}
                  disabled={resending || !email}
                  className="resend-button"
                >
                  {resending ? '발송 중...' : '인증 이메일 재발송'}
                </button>
              </div>
            </div>

            <div className="action-links">
              <Link to="/login" className="link-button">
                로그인하러 가기
              </Link>
            </div>
          </>
        )}

        {status === 'loading' && (
          <>
            <div className="verify-icon loading">
              <div className="spinner"></div>
            </div>
            <h2>이메일 인증 중...</h2>
            <p>잠시만 기다려주세요.</p>
          </>
        )}

        {status === 'success' && (
          <>
            <div className="verify-icon success">
              <svg width="64" height="64" viewBox="0 0 24 24" fill="none">
                <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2" fill="none"/>
                <path d="M8 12L11 15L16 9" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
            </div>
            <h2>이메일 인증 완료!</h2>
            <p>{message}</p>
            <p className="redirect-message">잠시 후 로그인 페이지로 이동합니다...</p>
            <Link to="/login" className="login-link-button">
              로그인하러 가기
            </Link>
          </>
        )}

        {status === 'error' && (
          <>
            <div className="verify-icon error">
              <svg width="64" height="64" viewBox="0 0 24 24" fill="none">
                <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2" fill="none"/>
                <path d="M12 8V12M12 16H12.01" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
              </svg>
            </div>
            <h2>인증 실패</h2>
            <p>{message}</p>
            
            <div className="resend-section">
              <p>인증 이메일을 받지 못하셨나요?</p>
              <div className="resend-form">
                <input
                  type="email"
                  placeholder="이메일 주소"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="resend-input"
                />
                <button
                  onClick={handleResend}
                  disabled={resending || !email}
                  className="resend-button"
                >
                  {resending ? '발송 중...' : '인증 이메일 재발송'}
                </button>
              </div>
            </div>

            <div className="action-links">
              <Link to="/register" className="link-button">
                회원가입 다시 하기
              </Link>
              <Link to="/login" className="link-button">
                로그인하러 가기
              </Link>
            </div>
          </>
        )}
      </div>
    </div>
  );
};

export default VerifyEmail;

