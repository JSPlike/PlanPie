// src/components/Profile/ProfileEditModal.tsx
import React, { useState, useRef, useEffect } from 'react';
import { authAPI } from '../../services/api';
import { User } from '../../types/auth.types';
import './ProfileEditModal.css';

interface ProfileEditModalProps {
  user: User;
  isOpen: boolean;
  onClose: () => void;
  onUpdate: (updatedUser: User) => void;
}

const ProfileEditModal: React.FC<ProfileEditModalProps> = ({
  user,
  isOpen,
  onClose,
  onUpdate,
}) => {
  const [formData, setFormData] = useState({
    first_name: user.first_name || '',
    last_name: user.last_name || '',
    status_message: user.status_message || '',
    birth_date: user.birth_date ? user.birth_date.split('T')[0] : '',
    birth_date_public: user.birth_date_public || false,
  });
  const [profileImage, setProfileImage] = useState<File | null>(null);
  const [previewImage, setPreviewImage] = useState<string | null>(
    user.profile_image_url || null
  );
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (isOpen) {
      setFormData({
        first_name: user.first_name || '',
        last_name: user.last_name || '',
        status_message: user.status_message || '',
        birth_date: user.birth_date ? user.birth_date.split('T')[0] : '',
        birth_date_public: user.birth_date_public || false,
      });
      setPreviewImage(user.profile_image_url || null);
      setProfileImage(null);
      setError('');
    }
  }, [isOpen, user]);

  const handleImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      if (file.size > 5 * 1024 * 1024) {
        setError('이미지 크기는 5MB 이하여야 합니다.');
        return;
      }
      setProfileImage(file);
      const reader = new FileReader();
      reader.onloadend = () => {
        setPreviewImage(reader.result as string);
      };
      reader.readAsDataURL(file);
      setError('');
    }
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value, type } = e.target;
    if (type === 'checkbox') {
      const checked = (e.target as HTMLInputElement).checked;
      setFormData(prev => ({ ...prev, [name]: checked }));
    } else {
      setFormData(prev => ({ ...prev, [name]: value }));
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const formDataToSend = new FormData();
      
      // 프로필 이미지가 있으면 추가
      if (profileImage) {
        formDataToSend.append('profile_image', profileImage);
      }
      
      // 다른 필드들 추가
      formDataToSend.append('first_name', formData.first_name);
      formDataToSend.append('last_name', formData.last_name);
      formDataToSend.append('status_message', formData.status_message);
      if (formData.birth_date) {
        formDataToSend.append('birth_date', formData.birth_date);
      }
      formDataToSend.append('birth_date_public', formData.birth_date_public.toString());

      const response = await authAPI.updateProfile(formDataToSend);
      onUpdate(response.data);
    } catch (error: any) {
      console.error('프로필 업데이트 실패:', error);
      setError(error.response?.data?.detail || error.response?.data?.message || '프로필 업데이트에 실패했습니다.');
    } finally {
      setLoading(false);
    }
  };

  const getInitials = (): string => {
    const firstName = formData.first_name || '';
    const lastName = formData.last_name || '';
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

  if (!isOpen) return null;

  return (
    <div className="profile-edit-modal-overlay" onClick={onClose}>
      <div className="profile-edit-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>프로필 수정</h2>
          <button className="modal-close-button" onClick={onClose}>×</button>
        </div>

        <form onSubmit={handleSubmit} className="modal-form">
          {/* 프로필 이미지 */}
          <div className="form-group">
            <label className="form-label">프로필 사진</label>
            <div className="profile-image-upload">
              <div className="profile-image-preview">
                {previewImage ? (
                  <img src={previewImage} alt="프로필 미리보기" />
                ) : (
                  <div className="profile-image-placeholder">
                    {getInitials()}
                  </div>
                )}
              </div>
              <div className="profile-image-actions">
                <button
                  type="button"
                  className="image-upload-button"
                  onClick={() => fileInputRef.current?.click()}
                >
                  사진 변경
                </button>
                {previewImage && (
                  <button
                    type="button"
                    className="image-remove-button"
                    onClick={() => {
                      setPreviewImage(null);
                      setProfileImage(null);
                      if (fileInputRef.current) {
                        fileInputRef.current.value = '';
                      }
                    }}
                  >
                    제거
                  </button>
                )}
              </div>
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleImageChange}
                style={{ display: 'none' }}
              />
            </div>
          </div>

          {/* 이름 */}
          <div className="form-row">
            <div className="form-group">
              <label className="form-label">이름</label>
              <input
                type="text"
                name="first_name"
                value={formData.first_name}
                onChange={handleInputChange}
                className="form-input"
                placeholder="이름"
              />
            </div>
            <div className="form-group">
              <label className="form-label">성</label>
              <input
                type="text"
                name="last_name"
                value={formData.last_name}
                onChange={handleInputChange}
                className="form-input"
                placeholder="성"
              />
            </div>
          </div>

          {/* 상태 메시지 */}
          <div className="form-group">
            <label className="form-label">상태 메시지</label>
            <textarea
              name="status_message"
              value={formData.status_message}
              onChange={handleInputChange}
              className="form-textarea"
              placeholder="상태 메시지를 입력하세요 (최대 100자)"
              maxLength={100}
              rows={3}
            />
            <span className="char-count">{formData.status_message.length}/100</span>
          </div>

          {/* 생년월일 */}
          <div className="form-group">
            <label className="form-label">생년월일</label>
            <input
              type="date"
              name="birth_date"
              value={formData.birth_date}
              onChange={handleInputChange}
              className="form-input"
            />
          </div>

          {/* 생년월일 공개 여부 */}
          <div className="form-group">
            <label className="checkbox-label">
              <input
                type="checkbox"
                name="birth_date_public"
                checked={formData.birth_date_public}
                onChange={handleInputChange}
              />
              <span>생년월일 공개</span>
            </label>
          </div>

          {error && (
            <div className="form-error">
              {error}
            </div>
          )}

          <div className="modal-actions">
            <button
              type="button"
              className="cancel-button"
              onClick={onClose}
              disabled={loading}
            >
              취소
            </button>
            <button
              type="submit"
              className="save-button"
              disabled={loading}
            >
              {loading ? '저장 중...' : '저장'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default ProfileEditModal;

