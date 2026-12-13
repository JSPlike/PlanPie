// src/pages/Profile/ProfileDetail.tsx
import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { authAPI } from '../../services/api';
import { User } from '../../types/auth.types';
import ProfileEditModal from '../../components/Profile/ProfileEditModal';
import './ProfileDetail.css';

const ProfileDetail: React.FC = () => {
  const navigate = useNavigate();
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string>('');
  const [isEditModalOpen, setIsEditModalOpen] = useState<boolean>(false);

  useEffect(() => {
    fetchProfile();
  }, []);

  const fetchProfile = async (): Promise<void> => {
    try {
      setLoading(true);
      const response = await authAPI.getCurrentUser();
      setUser(response.data);
      setError('');
    } catch (error: any) {
      console.error('프로필 로드 실패:', error);
      setError('프로필을 불러올 수 없습니다.');
      
      if (error.response?.status === 401) {
        navigate('/login');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = (): void => {
    if (window.confirm('로그아웃 하시겠습니까?')) {
      authAPI.logout();
      navigate('/login');
    }
  };

  const formatDate = (dateString: string): string => {
    return new Date(dateString).toLocaleDateString('ko-KR', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  };

  const getInitials = (): string => {
    if (!user) return '?';
    const firstName = user.first_name || '';
    const lastName = user.last_name || '';
    const email = user.email || '';
    
    if (firstName && lastName) {
      return `${firstName[0]}${lastName[0]}`.toUpperCase();
    } else if (firstName) {
      return firstName.slice(0, 2).toUpperCase();
    } else if (email) {
      return email.slice(0, 2).toUpperCase();
    }
    return '?';
  };

  const getLoginMethodBadge = (method: string) => {
    const badges = {
      email: { label: '이메일', color: '#667eea', bgColor: '#e0e7ff' },
      google: { label: '구글', color: '#4285f4', bgColor: '#e3f2fd' },
      kakao: { label: '카카오', color: '#000', bgColor: '#FEE500' },
    };
    return badges[method as keyof typeof badges] || badges.email;
  };

  if (loading) {
    return (
      <div className="profile-loading">
        <div className="spinner"></div>
        <p>프로필을 불러오는 중...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="profile-error">
        <p>{error}</p>
        <button onClick={fetchProfile}>다시 시도</button>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="profile-error">
        <p>사용자 정보를 불러올 수 없습니다.</p>
      </div>
    );
  }

  const badge = getLoginMethodBadge(user.login_method);

  return (
    <div className="profile-detail-container">
      <div className="profile-header">
        <button className="back-button" onClick={() => navigate(-1)}>
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
            <path d="M15 18L9 12L15 6" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
          </svg>
          뒤로
        </button>
        <h1 className="profile-title">프로필</h1>
        <div className="header-actions">
          <button className="edit-button" onClick={() => setIsEditModalOpen(true)}>
            수정
          </button>
        </div>
      </div>

      <div className="profile-content">
        {/* 확대된 프로필 이미지 */}
        <div className="profile-card profile-image-card">
          <div className="profile-image-large">
            {user.profile_image_url ? (
              <img 
                src={user.profile_image_url} 
                alt="프로필" 
                className="profile-image-large-img"
              />
            ) : (
              <div className="profile-image-large-avatar">
                {getInitials()}
              </div>
            )}
          </div>
          <div className="profile-basic-info">
            <h2 className="profile-name">
              {user.first_name || user.last_name
                ? `${user.first_name} ${user.last_name}`.trim()
                : user.username}
            </h2>
            <p className="profile-username">@{user.username}</p>
            {user.email && (
              <p className="profile-email">{user.email}</p>
            )}
            {user.status_message && (
              <p className="profile-status-message">{user.status_message}</p>
            )}
          </div>

          <div className="profile-badges">
            <span 
              className="login-method-badge"
              style={{ 
                backgroundColor: badge.bgColor, 
                color: badge.color 
              }}
            >
              {badge.label}
            </span>
            {user.is_verified && (
              <span className="verified-badge">
                ✓ 인증됨
              </span>
            )}
            {user.is_staff && (
              <span className="staff-badge">
                스태프
              </span>
            )}
          </div>
        </div>

        {/* 상세 정보 */}
        <div className="profile-card">
          <h3 className="card-title">계정 정보</h3>
          <div className="info-grid">
            <div className="info-item">
              <span className="info-label">사용자 ID</span>
              <span className="info-value">{user.id}</span>
            </div>
            <div className="info-item">
              <span className="info-label">가입일</span>
              <span className="info-value">{formatDate(user.date_joined)}</span>
            </div>
            {user.last_login && (
              <div className="info-item">
                <span className="info-label">마지막 로그인</span>
                <span className="info-value">{formatDate(user.last_login)}</span>
              </div>
            )}
            {user.phone_number && (
              <div className="info-item">
                <span className="info-label">전화번호</span>
                <span className="info-value">{user.phone_number}</span>
              </div>
            )}
            {user.birth_date && (
              <div className="info-item">
                <span className="info-label">생년월일</span>
                <span className="info-value">{formatDate(user.birth_date)}</span>
              </div>
            )}
          </div>
        </div>

        {/* 액션 버튼 */}
        <div className="profile-actions">
          <button className="action-button primary" onClick={() => setIsEditModalOpen(true)}>
            프로필 수정
          </button>
          <button className="action-button secondary" onClick={() => navigate('/profile/password')}>
            비밀번호 변경
          </button>
          <button className="action-button danger" onClick={handleLogout}>
            로그아웃
          </button>
        </div>
      </div>

      {/* 프로필 수정 모달 */}
      {isEditModalOpen && user && (
        <ProfileEditModal
          user={user}
          isOpen={isEditModalOpen}
          onClose={() => setIsEditModalOpen(false)}
          onUpdate={(updatedUser) => {
            setUser(updatedUser);
            setIsEditModalOpen(false);
          }}
        />
      )}
    </div>
  );
};

export default ProfileDetail;

