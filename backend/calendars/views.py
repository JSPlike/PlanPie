# calendars/views.py
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.db import models
from django.shortcuts import get_object_or_404
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Calendar, CalendarTag, CalendarMember, Event, Checklist, ChecklistItem, Holiday
from .serializers import (
    CalendarSerializer,
    CalendarTagSerializer,
    CalendarMemberSerializer,
    EventSerializer,
    ChecklistSerializer,
    ChecklistItemSerializer,
    ChecklistItemCreateSerializer,
    ChecklistStatsSerializer,
    HolidaySerializer,
)

class CalendarViewSet(viewsets.ModelViewSet):
    """캘린더 ViewSet"""
    serializer_class = CalendarSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None  # 페이지네이션 비활성화
    
    def get_permissions(self):
        """action에 따라 permission 설정"""
        if self.action == 'get_by_share_token':
            return [AllowAny()]
        return [IsAuthenticated()]
    
    def get_queryset(self):
        """사용자가 접근 가능한 캘린더만 반환"""
        user = self.request.user
        
        # 공개 API인 경우 (AnonymousUser) 전체 캘린더 반환하지 않음
        # get_by_share_token action은 get_queryset을 사용하지 않으므로 문제 없음
        if not user.is_authenticated:
            # 인증되지 않은 사용자는 빈 queryset 반환
            # (실제로는 get_by_share_token에서 직접 조회하므로 사용되지 않음)
            return Calendar.objects.none()

        # 소유자이거나 멤버인 캘린더
        return Calendar.objects.filter(
            models.Q(owner=user) | 
            models.Q(members__user=user)
        ).distinct()
    
    def perform_create(self, serializer):
        """캘린더 생성 시 소유자 설정"""
        serializer.save(owner=self.request.user)
    
    @action(detail=False, methods=['get'])
    def check_calendars(self, request):
        """캘린더 존재 여부 확인"""
        calendars = self.get_queryset()
        owned_count = calendars.filter(owner=request.user).count()
        member_count = calendars.exclude(owner=request.user).count()
        return Response({
            'has_calendars': calendars.exists(),
            'owned_count': owned_count,
            'member_count': member_count,
            'should_redirect_to_create': not calendars.exists(),  # 생성 페이지 리다이렉트 여부
            'user_info': {
                'id': request.user.id,
                'email': request.user.email,
                'name': getattr(request.user, 'get_full_name', lambda: '')() or request.user.email
            }
        })
    
    @action(detail=True, methods=['get'])
    def tags(self, request, pk=None):
        """캘린더 태그 조회"""
        calendar = self.get_object()
        tags = calendar.tags.all().order_by('order')
        serializer = CalendarTagSerializer(tags, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['put'])
    def update_tags(self, request, pk=None):
        """캘린더 태그 업데이트"""
        calendar = self.get_object()
        
        # 관리자 권한 확인
        if not calendar.is_admin(request.user):
            return Response(
                {'error': '권한이 없습니다.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        tags_data = request.data.get('tags', [])
        
        for tag_data in tags_data:
            tag_id = tag_data.get('id')
            if tag_id:
                tag = CalendarTag.objects.filter(id=tag_id, calendar=calendar).first()
                if tag:
                    tag.name = tag_data.get('name', tag.name)
                    tag.color = tag_data.get('color', tag.color)
                    tag.order = tag_data.get('order', tag.order)
                    tag.save()
        
        tags = calendar.tags.all().order_by('order')
        serializer = CalendarTagSerializer(tags, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def members(self, request, pk=None):
        """캘린더 멤버 조회"""
        calendar = self.get_object()
        members = calendar.members.all()
        serializer = CalendarMemberSerializer(members, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def events(self, request, pk=None):
        """캘린더 이벤트 조회"""
        calendar = self.get_object()
        events = calendar.events.all()
        serializer = EventSerializer(events, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def share_link(self, request, pk=None):
        """공유 링크 조회"""
        calendar = self.get_object()
        
        # 관리자 권한 확인
        if not calendar.is_admin(request.user):
            return Response(
                {'error': '권한이 없습니다.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # share_token이 없으면 생성
        if not calendar.share_token:
            import secrets
            calendar.share_token = secrets.token_urlsafe(32)
            calendar.save()
        
        return Response({
            'share_token': calendar.share_token,
            'share_url': calendar.get_share_url(),
        })
    
    @action(detail=True, methods=['post'])
    def generate_share_link(self, request, pk=None):
        """공유 링크 생성/재생성"""
        calendar = self.get_object()
        
        # 관리자 권한 확인
        if not calendar.is_admin(request.user):
            return Response(
                {'error': '권한이 없습니다.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # share_token 재생성
        import secrets
        calendar.share_token = secrets.token_urlsafe(32)
        calendar.save()
        
        return Response({
            'share_token': calendar.share_token,
            'share_url': calendar.get_share_url(),
            'message': '새로운 공유 링크가 생성되었습니다.',
        })
    
    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def get_by_share_token(self, request):
        """share_token으로 캘린더 정보 조회 (공개 API, 인증 불필요)"""
        share_token = request.query_params.get('share_token')
        
        if not share_token:
            return Response(
                {'error': 'share_token이 필요합니다.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # get_queryset을 사용하지 않고 직접 조회
            calendar = Calendar.objects.get(share_token=share_token)
            # 공개 API이므로 request.user가 없을 수 있음
            # serializer에서 request.user를 사용하는 필드가 있을 수 있으므로 주의
            serializer = CalendarSerializer(calendar, context={'request': request})
            return Response(serializer.data)
        except Calendar.DoesNotExist:
            return Response(
                {'error': '유효하지 않은 공유 링크입니다.'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['post'])
    def join_by_link(self, request):
        """공유 링크로 캘린더 참여"""
        share_token = request.data.get('share_token')
        
        if not share_token:
            return Response(
                {'error': 'share_token이 필요합니다.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            calendar = Calendar.objects.get(share_token=share_token)
            user = request.user
            
            # 이미 멤버인지 확인
            if calendar.owner == user:
                return Response(
                    {'error': '이미 캘린더 소유자입니다.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if calendar.members.filter(user=user).exists():
                return Response(
                    {'error': '이미 캘린더 멤버입니다.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # 멤버로 추가
            CalendarMember.objects.create(
                calendar=calendar,
                user=user,
                role='member'
            )
            
            serializer = CalendarSerializer(calendar, context={'request': request})
            return Response({
                'calendar': serializer.data,
                'message': '캘린더에 참여했습니다.',
            })
            
        except Calendar.DoesNotExist:
            return Response(
                {'error': '유효하지 않은 공유 링크입니다.'},
                status=status.HTTP_404_NOT_FOUND
            )


class EventViewSet(viewsets.ModelViewSet):
    """이벤트 ViewSet"""
    serializer_class = EventSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """사용자가 접근 가능한 이벤트만 반환"""
        user = self.request.user
        return Event.objects.filter(
            calendar__in=Calendar.objects.filter(
                models.Q(owner=user) | 
                models.Q(members__user=user)
            )
        ).distinct()
    
    def perform_create(self, serializer):
        """이벤트 생성 시 생성자 설정"""
        serializer.save(created_by=self.request.user)
    
    @action(detail=False, methods=['get'])
    def calendar_events(self, request):
        """특정 캘린더의 이벤트 조회"""
        calendar_id = request.query_params.get('calendar_id')
        if not calendar_id:
            return Response(
                {'error': 'calendar_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        events = self.get_queryset().filter(calendar_id=calendar_id)
        serializer = self.get_serializer(events, many=True)
        return Response(serializer.data)


class ChecklistViewSet(viewsets.ModelViewSet):
    """체크리스트 ViewSet"""
    serializer_class = ChecklistSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """사용자가 접근 가능한 체크리스트만 반환"""
        user = self.request.user
        return Checklist.objects.filter(
            calendar__in=Calendar.objects.filter(
                models.Q(owner=user) | 
                models.Q(members__user=user)
            )
        ).distinct()
    
    def perform_create(self, serializer):
        """체크리스트 생성 시 생성자 설정"""
        serializer.save(created_by=self.request.user)
    
    @action(detail=False, methods=['get'])
    def by_date(self, request):
        """날짜로 체크리스트 조회"""
        date_str = request.query_params.get('date')
        calendar_id = request.query_params.get('calendar_id')
        
        if not date_str:
            return Response(
                {'error': 'date 파라미터가 필요합니다.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': '날짜 형식이 올바르지 않습니다. (YYYY-MM-DD)'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset().filter(date=date)
        
        if calendar_id:
            queryset = queryset.filter(calendar_id=calendar_id)
        
        checklist = queryset.first()
        
        if checklist:
            serializer = self.get_serializer(checklist)
            return Response(serializer.data)
        else:
            # 체크리스트가 없으면 빈 응답 반환
            return Response({
                'id': None,
                'calendar': calendar_id,
                'date': date_str,
                'items': [],
                'completion_rate': 0,
                'created_by': None,
                'can_edit': True,
            })
    
    @action(detail=True, methods=['post'])
    def add_item(self, request, pk=None):
        """체크리스트 항목 추가"""
        checklist = self.get_object()
        
        if not checklist.can_edit(request.user):
            return Response(
                {'error': '권한이 없습니다.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = ChecklistItemCreateSerializer(data=request.data)
        if serializer.is_valid():
            item = serializer.save(checklist=checklist)
            return Response(ChecklistItemSerializer(item).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['put'])
    def update_item(self, request, pk=None):
        """체크리스트 항목 수정"""
        checklist = self.get_object()
        item_id = request.data.get('item_id')
        
        if not checklist.can_edit(request.user):
            return Response(
                {'error': '권한이 없습니다.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            item = checklist.items.get(id=item_id)
        except ChecklistItem.DoesNotExist:
            return Response(
                {'error': '항목을 찾을 수 없습니다.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = ChecklistItemSerializer(item, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['delete'])
    def delete_item(self, request, pk=None):
        """체크리스트 항목 삭제"""
        checklist = self.get_object()
        item_id = request.query_params.get('item_id')
        
        if not checklist.can_edit(request.user):
            return Response(
                {'error': '권한이 없습니다.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            item = checklist.items.get(id=item_id)
            item.delete()
            return Response({'message': '항목이 삭제되었습니다.'}, status=status.HTTP_204_NO_CONTENT)
        except ChecklistItem.DoesNotExist:
            return Response(
                {'error': '항목을 찾을 수 없습니다.'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['patch'])
    def toggle_item(self, request, pk=None):
        """체크리스트 항목 완료 토글"""
        checklist = self.get_object()
        item_id = request.data.get('item_id')
        
        if not checklist.can_edit(request.user):
            return Response(
                {'error': '권한이 없습니다.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            item = checklist.items.get(id=item_id)
            item.is_completed = not item.is_completed
            item.save()
            return Response(ChecklistItemSerializer(item).data)
        except ChecklistItem.DoesNotExist:
            return Response(
                {'error': '항목을 찾을 수 없습니다.'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """체크리스트 통계 조회"""
        calendar_id = request.query_params.get('calendar_id')
        period = request.query_params.get('period', 'week')  # 'day', 'week', 'month'
        
        if not calendar_id:
            return Response(
                {'error': 'calendar_id 파라미터가 필요합니다.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 캘린더 권한 확인
        try:
            calendar = Calendar.objects.get(id=calendar_id)
            if not calendar.can_edit_event(request.user):
                return Response(
                    {'error': '권한이 없습니다.'},
                    status=status.HTTP_403_FORBIDDEN
                )
        except Calendar.DoesNotExist:
            return Response(
                {'error': '캘린더를 찾을 수 없습니다.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        today = timezone.now().date()
        
        if period == 'day':
            # 일별 통계 (오늘)
            checklists = Checklist.objects.filter(
                calendar_id=calendar_id,
                date=today
            )
            stats = []
            for checklist in checklists:
                stats.append({
                    'date': checklist.date.isoformat(),
                    'completion_rate': checklist.completion_rate,
                    'total_items': checklist.items.count(),
                    'completed_items': checklist.items.filter(is_completed=True).count(),
                })
            return Response(stats)
        
        elif period == 'week':
            # 주별 통계 (이번 주)
            start_date = today - timedelta(days=today.weekday())
            end_date = start_date + timedelta(days=6)
            checklists = Checklist.objects.filter(
                calendar_id=calendar_id,
                date__range=[start_date, end_date]
            ).order_by('date')
            
            stats = []
            for i in range(7):
                date = start_date + timedelta(days=i)
                checklist = checklists.filter(date=date).first()
                if checklist:
                    stats.append({
                        'date': date.isoformat(),
                        'completion_rate': checklist.completion_rate,
                        'total_items': checklist.items.count(),
                        'completed_items': checklist.items.filter(is_completed=True).count(),
                    })
                else:
                    stats.append({
                        'date': date.isoformat(),
                        'completion_rate': 0,
                        'total_items': 0,
                        'completed_items': 0,
                    })
            return Response(stats)
        
        elif period == 'month':
            # 월별 통계 (이번 달)
            start_date = today.replace(day=1)
            if start_date.month == 12:
                end_date = start_date.replace(year=start_date.year + 1, month=1) - timedelta(days=1)
            else:
                end_date = start_date.replace(month=start_date.month + 1) - timedelta(days=1)
            
            checklists = Checklist.objects.filter(
                calendar_id=calendar_id,
                date__range=[start_date, end_date]
            ).order_by('date')
            
            # 주 단위로 그룹화
            stats = []
            current_week_start = start_date - timedelta(days=start_date.weekday())
            
            while current_week_start <= end_date:
                week_end = current_week_start + timedelta(days=6)
                week_checklists = checklists.filter(
                    date__range=[current_week_start, week_end]
                )
                
                total_items = sum(c.items.count() for c in week_checklists)
                completed_items = sum(c.items.filter(is_completed=True).count() for c in week_checklists)
                completion_rate = int((completed_items / total_items * 100)) if total_items > 0 else 0
                
                stats.append({
                    'week_start': current_week_start.isoformat(),
                    'week_end': week_end.isoformat(),
                    'completion_rate': completion_rate,
                    'total_items': total_items,
                    'completed_items': completed_items,
                })
                
                current_week_start += timedelta(days=7)
            
            return Response(stats)
        
        return Response(
            {'error': 'period는 day, week, month 중 하나여야 합니다.'},
            status=status.HTTP_400_BAD_REQUEST
        )


class HolidayViewSet(viewsets.ReadOnlyModelViewSet):
    """공휴일 ViewSet (읽기 전용)"""
    serializer_class = HolidaySerializer
    permission_classes = [AllowAny]  # 인증 없이도 조회 가능
    pagination_class = None
    
    def get_queryset(self):
        """공휴일 목록 조회 (날짜 범위 필터링 가능)"""
        queryset = Holiday.objects.all()
        
        # 날짜 범위 필터링
        start_date = self.request.query_params.get('start_date', None)
        end_date = self.request.query_params.get('end_date', None)
        
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)
        
        # 년도 필터링
        year = self.request.query_params.get('year', None)
        if year:
            queryset = queryset.filter(date__year=year)
        
        # 공휴일 유형 필터링
        holiday_type = self.request.query_params.get('type', None)
        if holiday_type:
            queryset = queryset.filter(holiday_type=holiday_type)
        
        return queryset.order_by('date')
