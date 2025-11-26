from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .serializers import TaskSerializer, TaskWithScoreSerializer
from .scoring import TaskScorer

@api_view(['POST'])
def analyze_tasks(request):
    """
    Analyze and score a list of tasks.
    Accepts a list of tasks and returns them sorted by priority.
    """
    try:
        tasks_data = request.data.get('tasks', [])
        strategy = request.data.get('strategy', 'smart_balance')
        
        if not tasks_data:
            return Response(
                {'error': 'No tasks provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate tasks
        serializer = TaskSerializer(data=tasks_data, many=True)
        if not serializer.is_valid():
            return Response(
                {'error': 'Invalid task data', 'details': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Score tasks using the selected strategy
        scorer = TaskScorer(strategy=strategy)
        scored_tasks = scorer.score_tasks(serializer.validated_data)
        
        # Serialize response
        response_serializer = TaskWithScoreSerializer(scored_tasks, many=True)
        
        return Response({
            'strategy': strategy,
            'total_tasks': len(scored_tasks),
            'tasks': response_serializer.data
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response(
            {'error': f'An error occurred: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
def suggest_tasks(request):
    """
    Get top 3 suggested tasks to work on today.
    Returns detailed suggestions with explanations.
    """
    try:
        tasks_data = request.data.get('tasks', [])
        strategy = request.data.get('strategy', 'smart_balance')
        limit = request.data.get('limit', 3)
        
        if not tasks_data:
            return Response(
                {'error': 'No tasks provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate tasks
        serializer = TaskSerializer(data=tasks_data, many=True)
        if not serializer.is_valid():
            return Response(
                {'error': 'Invalid task data', 'details': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get suggestions
        scorer = TaskScorer(strategy=strategy)
        suggestions = scorer.get_top_suggestions(serializer.validated_data, limit=limit)
        
        return Response({
            'strategy': strategy,
            'suggestion_count': len(suggestions),
            'message': f'Here are your top {len(suggestions)} tasks to focus on today:',
            'suggestions': suggestions
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response(
            {'error': f'An error occurred: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def health_check(request):
    """Simple health check endpoint."""
    return Response({
        'status': 'healthy',
        'message': 'Task Analyzer API is running'
    }, status=status.HTTP_200_OK)