/**
 * CalendarGridD 컴포넌트
 * 
 * 이 컴포넌트는 일별 캘린더 뷰를 렌더링합니다.
 * 다음과 같은 기능을 제공합니다:
 * 
 * 1. 일별 체크리스트 표시 및 관리
 * 2. 체크리스트 항목 추가/수정/삭제
 * 3. 체크리스트 항목 완료 토글
 * 4. 완료율 표시
 * 5. 해당 날짜의 이벤트 표시
 * 6. 시간 슬롯 클릭 이벤트 처리
 * 
 * 주요 기능:
 * - 체크리스트: 날짜별로 체크리스트 항목 관리
 * - 완료율: 체크리스트 완료율을 퍼센트로 표시
 * - 이벤트: 해당 날짜의 시간 지정 이벤트 표시
 */

// src/components/Calendar/CalendarGridD.tsx
import React, { useState, useEffect, useMemo } from 'react';
import styles from './CalendarGridD.module.css';
import { format, parseISO, isSameDay, startOfDay, addHours, differenceInMinutes } from 'date-fns';
import { ko } from 'date-fns/locale';
import { Event, Calendar, Checklist, ChecklistItem } from '../../types/calendar.types';
import { calendarAPI } from '../../services/calendarApi';
import { toast } from 'react-toastify';
import { AiOutlineEdit, AiOutlineDelete } from 'react-icons/ai';

interface CalendarGridDProps {
  currentDate: Date;
  selectedDate: Date | null;
  events: Event[];
  calendars: Calendar[];
  onDateClick: (date: Date) => void;
  onDateSelect: (date: Date) => void;
  onTimeSlotClick?: (date: Date, hour: number) => void;
  onEventClick: (event: Event) => void;
  onEventDelete: (eventId: string) => void;
  onShowDateEvents?: (date: Date) => void;
}

const CalendarGridD: React.FC<CalendarGridDProps> = ({
  currentDate,
  selectedDate,
  events,
  calendars,
  onDateClick,
  onDateSelect,
  onTimeSlotClick,
  onEventClick,
  onEventDelete,
  onShowDateEvents,
}) => {
  const displayDate = selectedDate || currentDate;
  const dateStr = format(displayDate, 'yyyy-MM-dd');
  
  const [checklist, setChecklist] = useState<Checklist | null>(null);
  const [loading, setLoading] = useState(false);
  const [newItemTitle, setNewItemTitle] = useState('');
  const [editingItemId, setEditingItemId] = useState<string | null>(null);
  const [editingTitle, setEditingTitle] = useState('');
  const [selectedCalendarId, setSelectedCalendarId] = useState<string | null>(
    calendars.length > 0 ? calendars[0].id : null
  );

  // 해당 날짜의 이벤트 필터링
  const dayEvents = useMemo(() => {
    return events.filter(event => {
      const eventStart = parseISO(event.start_date);
      return isSameDay(eventStart, displayDate);
    });
  }, [events, displayDate]);

  // 체크리스트 조회
  useEffect(() => {
    if (!selectedCalendarId) return;
    
    const fetchChecklist = async () => {
      try {
        setLoading(true);
        const response = await calendarAPI.getChecklistByDate(dateStr, selectedCalendarId);
        setChecklist(response.data);
      } catch (error: any) {
        if (error.response?.status !== 404) {
          console.error('체크리스트 조회 실패:', error);
        } else {
          // 체크리스트가 없으면 빈 체크리스트로 설정
          setChecklist({
            id: null,
            calendar: selectedCalendarId,
            date: dateStr,
            items: [],
            completion_rate: 0,
            can_edit: true,
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString(),
          });
        }
      } finally {
        setLoading(false);
      }
    };

    fetchChecklist();
  }, [dateStr, selectedCalendarId]);

  // 체크리스트 생성 (알림 표시 옵션 포함)
  const createChecklist = async (showNotification: boolean = true) => {
    if (!selectedCalendarId) return;
    
    try {
      const response = await calendarAPI.createChecklist({
        calendar: selectedCalendarId,
        date: dateStr,
      });
      setChecklist(response.data);
      if (showNotification) {
        toast.success('체크리스트가 생성되었습니다.');
      }
      return response.data;
    } catch (error: any) {
      console.error('체크리스트 생성 실패:', error);
      if (showNotification) {
        toast.error('체크리스트 생성에 실패했습니다.');
      }
      throw error;
    }
  };

  // 체크리스트 항목 추가
  const handleAddItem = async () => {
    if (!newItemTitle.trim() || !checklist) return;
    
    if (!checklist.id) {
      // 체크리스트가 없으면 생성 (알림 없이)
      try {
        const newChecklist = await createChecklist(false);
        if (!newChecklist?.id) return;
        
        // 항목 추가
        await calendarAPI.addChecklistItem(newChecklist.id, {
          title: newItemTitle.trim(),
          order: checklist.items.length,
        });
        setNewItemTitle('');
        // 체크리스트 다시 조회
        const updatedResponse = await calendarAPI.getChecklistByDate(dateStr, selectedCalendarId!);
        setChecklist(updatedResponse.data);
        toast.success('항목이 추가되었습니다.');
      } catch (error: any) {
        console.error('항목 추가 실패:', error);
        toast.error('항목 추가에 실패했습니다.');
      }
    } else {
      try {
        await calendarAPI.addChecklistItem(checklist.id, {
          title: newItemTitle.trim(),
          order: checklist.items.length,
        });
        setNewItemTitle('');
        // 체크리스트 다시 조회
        const updatedResponse = await calendarAPI.getChecklistByDate(dateStr, selectedCalendarId!);
        setChecklist(updatedResponse.data);
        toast.success('항목이 추가되었습니다.');
      } catch (error: any) {
        console.error('항목 추가 실패:', error);
        toast.error('항목 추가에 실패했습니다.');
      }
    }
  };

  // 체크리스트 항목 완료 토글
  const handleToggleItem = async (itemId: string) => {
    if (!checklist?.id) return;
    
    try {
      await calendarAPI.toggleChecklistItem(checklist.id, itemId);
      // 체크리스트 다시 조회
      const updatedResponse = await calendarAPI.getChecklistByDate(dateStr, selectedCalendarId!);
      setChecklist(updatedResponse.data);
    } catch (error: any) {
      console.error('항목 토글 실패:', error);
      toast.error('항목 상태 변경에 실패했습니다.');
    }
  };

  // 체크리스트 항목 삭제
  const handleDeleteItem = async (itemId: string) => {
    if (!checklist?.id) return;
    
    try {
      await calendarAPI.deleteChecklistItem(checklist.id, itemId);
      // 체크리스트 다시 조회
      const updatedResponse = await calendarAPI.getChecklistByDate(dateStr, selectedCalendarId!);
      setChecklist(updatedResponse.data);
      toast.success('항목이 삭제되었습니다.');
    } catch (error: any) {
      console.error('항목 삭제 실패:', error);
      toast.error('항목 삭제에 실패했습니다.');
    }
  };

  // 체크리스트 항목 수정 시작
  const handleStartEdit = (item: ChecklistItem) => {
    setEditingItemId(item.id);
    setEditingTitle(item.title);
  };

  // 체크리스트 항목 수정 완료
  const handleSaveEdit = async () => {
    if (!checklist?.id || !editingItemId || !editingTitle.trim()) return;
    
    try {
      await calendarAPI.updateChecklistItem(checklist.id, editingItemId, {
        title: editingTitle.trim(),
      });
      setEditingItemId(null);
      setEditingTitle('');
      // 체크리스트 다시 조회
      const updatedResponse = await calendarAPI.getChecklistByDate(dateStr, selectedCalendarId!);
      setChecklist(updatedResponse.data);
      toast.success('항목이 수정되었습니다.');
    } catch (error: any) {
      console.error('항목 수정 실패:', error);
      toast.error('항목 수정에 실패했습니다.');
    }
  };

  // 시간 슬롯 생성 (30분 단위)
  const timeSlots = useMemo(() => {
    const slots = [];
    for (let halfHour = 0; halfHour < 48; halfHour++) {
      const hour = Math.floor(halfHour / 2);
      const minutes = (halfHour % 2) * 30;
      slots.push({ hour, minutes });
    }
    return slots;
  }, []);

  // 시간 라벨 생성 (1시간 단위)
  const timeLabels = useMemo(() => {
    const labels = [];
    for (let hour = 0; hour < 24; hour++) {
      const date = addHours(startOfDay(displayDate), hour);
      const isAM = hour < 12;
      const displayHour = hour === 0 ? 12 : hour > 12 ? hour - 12 : hour;
      labels.push({
        hour,
        label: hour === 0 ? '' : `${displayHour}${isAM ? 'AM' : 'PM'}`,
      });
    }
    return labels;
  }, [displayDate]);

  // 시간 지정 이벤트 계산
  const timedEvents = useMemo(() => {
    return dayEvents
      .filter(event => !event.all_day)
      .map(event => {
        const start = parseISO(event.start_date);
        const end = parseISO(event.end_date);
        const startMinutes = start.getHours() * 60 + start.getMinutes();
        const durationMinutes = differenceInMinutes(end, start);
        const top = (startMinutes / 60) * 90; // 90px per hour
        const height = Math.max((durationMinutes / 60) * 90, 45); // 최소 45px (30분)
        
        return {
          event,
          top,
          height,
        };
      });
  }, [dayEvents]);

  return (
    <div className={styles.dayView}>
      {/* 헤더 */}
      <div className={styles.dayHeader}>
        <div className={styles.dateInfo}>
          <h2 className={styles.dateTitle}>{format(displayDate, 'yyyy년 M월 d일 EEEE', { locale: ko })}</h2>
          {checklist && (
            <div className={styles.completionRate}>
              <span className={styles.rateLabel}>완료율</span>
              <div className={styles.progressBar}>
                <div 
                  className={styles.progressFill} 
                  style={{ width: `${checklist.completion_rate}%` }}
                />
              </div>
              <span className={styles.rateValue}>{checklist.completion_rate}%</span>
            </div>
          )}
        </div>
        
        {/* 캘린더 선택 */}
        {calendars.length > 1 && (
          <select 
            className={styles.calendarSelect}
            value={selectedCalendarId || ''}
            onChange={(e) => setSelectedCalendarId(e.target.value)}
          >
            {calendars.map(cal => (
              <option key={cal.id} value={cal.id}>{cal.name}</option>
            ))}
          </select>
        )}
      </div>

      <div className={styles.dayContent}>
        {/* 체크리스트 섹션 */}
        <div className={styles.checklistSection}>
          <h3 className={styles.sectionTitle}>체크리스트</h3>
          
          {loading ? (
            <div className={styles.loading}>로딩 중...</div>
          ) : (
            <>
              {/* 체크리스트 항목 목록 */}
              <div className={styles.checklistItems}>
                {checklist?.items.map((item) => (
                  <div key={item.id} className={styles.checklistItem}>
                    {editingItemId === item.id ? (
                      <div className={styles.editItem}>
                        <input
                          type="text"
                          className={styles.editInput}
                          value={editingTitle}
                          onChange={(e) => setEditingTitle(e.target.value)}
                          onKeyPress={(e) => {
                            if (e.key === 'Enter') handleSaveEdit();
                            if (e.key === 'Escape') {
                              setEditingItemId(null);
                              setEditingTitle('');
                            }
                          }}
                          autoFocus
                        />
                        <button 
                          className={styles.saveButton}
                          onClick={handleSaveEdit}
                        >
                          저장
                        </button>
                        <button 
                          className={styles.cancelButton}
                          onClick={() => {
                            setEditingItemId(null);
                            setEditingTitle('');
                          }}
                        >
                          취소
                        </button>
                      </div>
                    ) : (
                      <>
                        <button
                          className={`${styles.checkbox} ${item.is_completed ? styles.checked : ''}`}
                          onClick={() => handleToggleItem(item.id)}
                        >
                          {item.is_completed && <span className={styles.checkmark}>✓</span>}
                        </button>
                        <span 
                          className={`${styles.itemTitle} ${item.is_completed ? styles.completed : ''}`}
                          onDoubleClick={() => handleStartEdit(item)}
                        >
                          {item.title}
                        </span>
                        <button
                          className={styles.editButton}
                          onClick={() => handleStartEdit(item)}
                          title="수정"
                          aria-label="수정"
                        >
                          {AiOutlineEdit({})}
                        </button>
                        <button
                          className={styles.deleteButton}
                          onClick={() => handleDeleteItem(item.id)}
                          title="삭제"
                          aria-label="삭제"
                        >
                          {AiOutlineDelete({})}
                        </button>
                      </>
                    )}
                  </div>
                ))}
              </div>

              {/* 새 항목 추가 */}
              <div className={styles.addItemForm}>
                <input
                  type="text"
                  className={styles.addInput}
                  placeholder="새 항목 추가..."
                  value={newItemTitle}
                  onChange={(e) => setNewItemTitle(e.target.value)}
                  onKeyPress={(e) => {
                    if (e.key === 'Enter') handleAddItem();
                  }}
                />
                <button 
                  className={styles.addButton}
                  onClick={handleAddItem}
                  disabled={!newItemTitle.trim()}
                >
                  추가
                </button>
              </div>
            </>
          )}
        </div>

        {/* 이벤트 섹션 */}
        <div className={styles.eventsSection}>
          <h3 className={styles.sectionTitle}>일정</h3>
          
          {/* 종일 이벤트 */}
          {dayEvents.filter(e => e.all_day).length > 0 && (
            <div className={styles.allDayEvents}>
              {dayEvents
                .filter(e => e.all_day)
                .map(event => (
                  <div
                    key={event.id}
                    className={styles.allDayEvent}
                    style={{ borderLeftColor: event.color }}
                    onClick={() => onEventClick(event)}
                  >
                    {event.title}
                  </div>
                ))}
            </div>
          )}

          {/* 시간 그리드 */}
          <div className={styles.timeGrid}>
            {/* 시간 라벨 */}
            <div className={styles.timeGutter}>
              {timeLabels.map((label) => (
                <div key={label.hour} className={styles.timeGutterRow}>
                  {label.label && (
                    <time className={styles.timeText}>{label.label}</time>
                  )}
                </div>
              ))}
            </div>

            {/* 시간 그리드 및 이벤트 */}
            <div className={styles.timeGridContent}>
              {timeLabels.map((label) => (
                <div key={label.hour} className={styles.timeHourBlock}>
                  <div 
                    className={styles.timeHourRow}
                    onClick={() => {
                      if (onTimeSlotClick) {
                        const slotDate = addHours(startOfDay(displayDate), label.hour);
                        onTimeSlotClick(slotDate, label.hour);
                      }
                    }}
                  />
                  <div 
                    className={styles.timeHourRow}
                    onClick={() => {
                      if (onTimeSlotClick) {
                        const slotDate = addHours(startOfDay(displayDate), label.hour + 0.5);
                        onTimeSlotClick(slotDate, label.hour + 0.5);
                      }
                    }}
                  />
                </div>
              ))}

              {/* 시간 지정 이벤트 */}
              {timedEvents.map(({ event, top, height }) => (
                <div
                  key={event.id}
                  className={styles.timedEvent}
                  style={{
                    top: `${top}px`,
                    height: `${height}px`,
                    borderLeftColor: event.color,
                    backgroundColor: `${event.color}20`,
                  }}
                  onClick={() => onEventClick(event)}
                >
                  <div className={styles.eventTime}>
                    {format(parseISO(event.start_date), 'HH:mm')} - {format(parseISO(event.end_date), 'HH:mm')}
                  </div>
                  <div className={styles.eventTitle}>{event.title}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CalendarGridD;

