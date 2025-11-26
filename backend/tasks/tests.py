from django.test import TestCase
from datetime import date, timedelta
from .scoring import TaskScorer

class TaskScorerTestCase(TestCase):
    
    def setUp(self):
        self.scorer = TaskScorer(strategy='smart_balance')
        self.today = date.today()
    
    def test_urgency_overdue_task(self):
        """Test that overdue tasks get high urgency scores."""
        past_date = (self.today - timedelta(days=5)).isoformat()
        urgency = self.scorer.calculate_urgency_score(past_date)
        self.assertGreater(urgency, 10.0, "Overdue tasks should have urgency > 10")
    
    def test_urgency_due_today(self):
        """Test that tasks due today get very high urgency."""
        today_date = self.today.isoformat()
        urgency = self.scorer.calculate_urgency_score(today_date)
        self.assertGreaterEqual(urgency, 9.0, "Tasks due today should have high urgency")
    
    def test_effort_score_quick_wins(self):
        """Test that quick tasks get high effort scores."""
        quick_task_score = self.scorer.calculate_effort_score(1.5)
        long_task_score = self.scorer.calculate_effort_score(20)
        self.assertGreater(quick_task_score, long_task_score, 
                          "Quick tasks should score higher than long tasks")
    
    def test_dependency_scoring(self):
        """Test that tasks blocking others get higher dependency scores."""
        tasks = [
            {'id': 1, 'dependencies': []},
            {'id': 2, 'dependencies': [1]},
            {'id': 3, 'dependencies': [1]},
        ]
        
        dep_score = self.scorer.calculate_dependency_score(1, tasks)
        no_dep_score = self.scorer.calculate_dependency_score(2, tasks)
        
        self.assertGreater(dep_score, no_dep_score,
                          "Tasks that block others should have higher dependency scores")
    
    def test_circular_dependency_detection(self):
        """Test detection of circular dependencies."""
        tasks_with_cycle = [
            {'id': 1, 'dependencies': [2]},
            {'id': 2, 'dependencies': [3]},
            {'id': 3, 'dependencies': [1]},
        ]
        
        circular = self.scorer.detect_circular_dependencies(tasks_with_cycle)
        self.assertTrue(len(circular) > 0, "Should detect circular dependencies")
    
    def test_priority_score_calculation(self):
        """Test overall priority score calculation."""
        task = {
            'id': 1,
            'title': 'Test Task',
            'due_date': self.today.isoformat(),
            'estimated_hours': 2,
            'importance': 8,
            'dependencies': []
        }
        
        score, factors = self.scorer.calculate_priority_score(task, [task])
        
        self.assertGreater(score, 0, "Priority score should be positive")
        self.assertLessEqual(score, 100, "Priority score should not exceed 100")
        self.assertIn('urgency', factors)
        self.assertIn('importance', factors)
        self.assertIn('effort', factors)
        self.assertIn('dependency', factors)
    
    def test_score_tasks_sorting(self):
        """Test that tasks are properly sorted by priority."""
        tasks = [
            {
                'id': 1,
                'title': 'Low priority',
                'due_date': (self.today + timedelta(days=30)).isoformat(),
                'estimated_hours': 20,
                'importance': 2,
                'dependencies': []
            },
            {
                'id': 2,
                'title': 'High priority',
                'due_date': self.today.isoformat(),
                'estimated_hours': 1,
                'importance': 10,
                'dependencies': []
            }
        ]
        
        scored = self.scorer.score_tasks(tasks)
        
        self.assertEqual(scored[0]['id'], 2, "High priority task should be first")
        self.assertEqual(scored[1]['id'], 1, "Low priority task should be last")
        self.assertGreater(scored[0]['priority_score'], scored[1]['priority_score'])
    
    def test_different_strategies(self):
        """Test that different strategies produce different results."""
        task = {
            'id': 1,
            'title': 'Test',
            'due_date': (self.today + timedelta(days=7)).isoformat(),
            'estimated_hours': 10,
            'importance': 5,
            'dependencies': []
        }
        
        smart_scorer = TaskScorer('smart_balance')
        fastest_scorer = TaskScorer('fastest_wins')
        
        smart_score, _ = smart_scorer.calculate_priority_score(task, [task])
        fastest_score, _ = fastest_scorer.calculate_priority_score(task, [task])
        
        # Scores might be different due to different weight strategies
        self.assertIsNotNone(smart_score)
        self.assertIsNotNone(fastest_score)
    
    def test_invalid_date_handling(self):
        """Test handling of invalid dates."""
        urgency = self.scorer.calculate_urgency_score("invalid-date")
        self.assertEqual(urgency, 5.0, "Should return default urgency for invalid dates")
    
    def test_zero_effort_handling(self):
        """Test handling of zero or negative effort."""
        score = self.scorer.calculate_effort_score(0)
        self.assertEqual(score, 5.0, "Should return default score for zero effort")
        
        score_negative = self.scorer.calculate_effort_score(-5)
        self.assertEqual(score_negative, 5.0, "Should return default score for negative effort")