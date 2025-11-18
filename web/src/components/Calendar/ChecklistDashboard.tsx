/**
 * ChecklistDashboard 컴포넌트
 * 
 * 이 컴포넌트는 체크리스트 통계를 표시하는 대시보드입니다.
 * 다음과 같은 기능을 제공합니다:
 * 
 * 1. 주별 통계 표시 (이번 주 7일간의 완료율)
 * 2. 월별 통계 표시 (이번 달 주 단위 완료율)
 * 3. 완료율 차트/그래프 표시
 * 4. 기간 선택 (주별/월별)
 * 
 * 주요 기능:
 * - 주별: 일별 완료율을 바 차트로 표시
 * - 월별: 주별 평균 완료율을 표시
 */

// src/components/Calendar/ChecklistDashboard.tsx
import React, { useState, useEffect } from 'react';
import styles from './ChecklistDashboard.module.css';
import { format, parseISO, startOfWeek, endOfWeek, eachDayOfInterval, startOfMonth, endOfMonth } from 'date-fns';
import { ko } from 'date-fns/locale';
import { ChecklistStats, Calendar } from '../../types/calendar.types';
import { calendarAPI } from '../../services/calendarApi';
import { toast } from 'react-toastify';

interface ChecklistDashboardProps {
  calendars: Calendar[];
  selectedCalendarId?: string | null;
}

const ChecklistDashboard: React.FC<ChecklistDashboardProps> = ({
  calendars,
  selectedCalendarId,
}) => {
  const [period, setPeriod] = useState<'week' | 'month'>('week');
  const [stats, setStats] = useState<ChecklistStats[]>([]);
  const [loading, setLoading] = useState(false);
  const [currentCalendarId, setCurrentCalendarId] = useState<string | null>(
    selectedCalendarId || (calendars.length > 0 ? calendars[0].id : null)
  );

  // 통계 조회
  useEffect(() => {
    if (!currentCalendarId) return;

    const fetchStats = async () => {
      try {
        setLoading(true);
        const response = await calendarAPI.getChecklistStats(currentCalendarId, period);
        setStats(response.data);
      } catch (error: any) {
        console.error('통계 조회 실패:', error);
        toast.error('통계를 불러오는데 실패했습니다.');
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
  }, [currentCalendarId, period]);

  // 주별 통계 렌더링
  const renderWeekStats = () => {
    if (stats.length === 0) {
      return <div className={styles.emptyStats}>이번 주 체크리스트 데이터가 없습니다.</div>;
    }

    const maxRate = Math.max(...stats.map(s => s.completion_rate), 100);

    return (
      <div className={styles.weekStats}>
        {stats.map((stat, index) => {
          const date = stat.date ? parseISO(stat.date) : new Date();
          const dayName = format(date, 'EEE', { locale: ko });
          const dayNumber = format(date, 'd');
          const isToday = format(date, 'yyyy-MM-dd') === format(new Date(), 'yyyy-MM-dd');

          return (
            <div key={index} className={styles.weekDay}>
              <div className={styles.dayLabel}>
                <span className={styles.dayName}>{dayName}</span>
                <span className={`${styles.dayNumber} ${isToday ? styles.today : ''}`}>
                  {dayNumber}
                </span>
              </div>
              <div className={styles.barContainer}>
                <div 
                  className={styles.bar}
                  style={{ 
                    height: `${(stat.completion_rate / maxRate) * 100}%`,
                    backgroundColor: stat.completion_rate === 100 
                      ? '#6FCF97' 
                      : stat.completion_rate >= 50 
                        ? '#5C7AEA' 
                        : '#F2C94C'
                  }}
                />
              </div>
              <div className={styles.rateLabel}>{stat.completion_rate}%</div>
              <div className={styles.itemsLabel}>
                {stat.completed_items}/{stat.total_items}
              </div>
            </div>
          );
        })}
      </div>
    );
  };

  // 월별 통계 렌더링
  const renderMonthStats = () => {
    if (stats.length === 0) {
      return <div className={styles.emptyStats}>이번 달 체크리스트 데이터가 없습니다.</div>;
    }

    const maxRate = Math.max(...stats.map(s => s.completion_rate), 100);

    return (
      <div className={styles.monthStats}>
        {stats.map((stat, index) => {
          const weekStart = stat.week_start ? parseISO(stat.week_start) : new Date();
          const weekEnd = stat.week_end ? parseISO(stat.week_end) : new Date();
          const weekLabel = `${format(weekStart, 'M/d')} - ${format(weekEnd, 'M/d')}`;

          return (
            <div key={index} className={styles.monthWeek}>
              <div className={styles.weekLabel}>{weekLabel}</div>
              <div className={styles.barContainer}>
                <div 
                  className={styles.bar}
                  style={{ 
                    width: `${(stat.completion_rate / maxRate) * 100}%`,
                    backgroundColor: stat.completion_rate === 100 
                      ? '#6FCF97' 
                      : stat.completion_rate >= 50 
                        ? '#5C7AEA' 
                        : '#F2C94C'
                  }}
                />
              </div>
              <div className={styles.rateLabel}>{stat.completion_rate}%</div>
              <div className={styles.itemsLabel}>
                {stat.completed_items}/{stat.total_items}
              </div>
            </div>
          );
        })}
      </div>
    );
  };

  return (
    <div className={styles.dashboard}>
      <div className={styles.dashboardHeader}>
        <h3 className={styles.dashboardTitle}>체크리스트 통계</h3>
        
        {/* 캘린더 선택 */}
        {calendars.length > 1 && (
          <select
            className={styles.calendarSelect}
            value={currentCalendarId || ''}
            onChange={(e) => setCurrentCalendarId(e.target.value)}
          >
            {calendars.map(cal => (
              <option key={cal.id} value={cal.id}>{cal.name}</option>
            ))}
          </select>
        )}
      </div>

      {/* 기간 선택 */}
      <div className={styles.periodSelector}>
        <button
          className={`${styles.periodButton} ${period === 'week' ? styles.active : ''}`}
          onClick={() => setPeriod('week')}
        >
          주별
        </button>
        <button
          className={`${styles.periodButton} ${period === 'month' ? styles.active : ''}`}
          onClick={() => setPeriod('month')}
        >
          월별
        </button>
      </div>

      {/* 통계 표시 */}
      {loading ? (
        <div className={styles.loading}>로딩 중...</div>
      ) : (
        <div className={styles.statsContent}>
          {period === 'week' ? renderWeekStats() : renderMonthStats()}
        </div>
      )}
    </div>
  );
};

export default ChecklistDashboard;

