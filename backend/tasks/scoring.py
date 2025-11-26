from datetime import date, timedelta
from typing import List, Dict, Any

class TaskScorer:
    """
    Smart task priority scoring algorithm that balances multiple factors.
    """
    
    def __init__(self, strategy='smart_balance'):
        self.strategy = strategy
        self.weights = self._get_weights(strategy)
    
    def _get_weights(self, strategy):
        """Return weight configuration based on strategy."""
        weights = {
            'smart_balance': {
                'urgency': 0.35,
                'importance': 0.30,
                'effort': 0.20,
                'dependency': 0.15
            },
            'fastest_wins': {
                'urgency': 0.20,
                'importance': 0.20,
                'effort': 0.50,
                'dependency': 0.10
            },
            'high_impact': {
                'urgency': 0.15,
                'importance': 0.60,
                'effort': 0.10,
                'dependency': 0.15
            },
            'deadline_driven': {
                'urgency': 0.60,
                'importance': 0.20,
                'effort': 0.05,
                'dependency': 0.15
            }
        }
        return weights.get(strategy, weights['smart_balance'])
    
    def calculate_urgency_score(self, due_date_str):
        """
        Calculate urgency based on days until due date.
        Past due tasks get highest urgency.
        """
        try:
            due_date = date.fromisoformat(due_date_str) if isinstance(due_date_str, str) else due_date_str
        except (ValueError, TypeError):
            return 5.0  # Default medium urgency for invalid dates
        
        today = date.today()
        days_until_due = (due_date - today).days
        
        # Past due: maximum urgency
        if days_until_due < 0:
            overdue_penalty = min(abs(days_until_due) * 0.5, 5)
            return min(10.0, 10.0 + overdue_penalty)
        
        # Due today or tomorrow: very high urgency
        elif days_until_due <= 1:
            return 9.5
        
        # Due within a week: high urgency
        elif days_until_due <= 7:
            return 8.0 - (days_until_due - 2) * 0.3
        
        # Due within two weeks: moderate urgency
        elif days_until_due <= 14:
            return 6.0 - (days_until_due - 7) * 0.2
        
        # Due within a month: lower urgency
        elif days_until_due <= 30:
            return 4.0 - (days_until_due - 14) * 0.1
        
        # More than a month away: low urgency
        else:
            return max(1.0, 2.0 - (days_until_due - 30) * 0.02)
    
    def calculate_effort_score(self, estimated_hours):
        """
        Calculate effort score (inverted - lower hours = higher score).
        Quick wins are valuable.
        """
        if estimated_hours <= 0:
            return 5.0
        
        # Quick tasks (< 2 hours) get high scores
        if estimated_hours < 2:
            return 9.0
        
        # Short tasks (2-4 hours) get good scores
        elif estimated_hours <= 4:
            return 7.5
        
        # Medium tasks (4-8 hours)
        elif estimated_hours <= 8:
            return 6.0
        
        # Long tasks (8-16 hours)
        elif estimated_hours <= 16:
            return 4.0
        
        # Very long tasks
        else:
            return max(1.0, 3.0 - (estimated_hours - 16) * 0.1)
    
    def calculate_dependency_score(self, task_id, all_tasks):
        """
        Calculate how many tasks depend on this one.
        Tasks that block others should be prioritized.
        """
        blocking_count = 0
        
        for task in all_tasks:
            dependencies = task.get('dependencies', [])
            if task_id in dependencies:
                blocking_count += 1
        
        # More tasks blocked = higher priority
        if blocking_count == 0:
            return 3.0
        elif blocking_count == 1:
            return 6.0
        elif blocking_count == 2:
            return 8.0
        else:
            return min(10.0, 8.0 + blocking_count * 0.5)
    
    def detect_circular_dependencies(self, tasks):
        """
        Detect circular dependencies using depth-first search.
        Returns list of task IDs involved in cycles.
        """
        def has_cycle(task_id, visited, rec_stack, task_map):
            visited.add(task_id)
            rec_stack.add(task_id)
            
            if task_id in task_map:
                dependencies = task_map[task_id].get('dependencies', [])
                for dep_id in dependencies:
                    if dep_id not in visited:
                        if has_cycle(dep_id, visited, rec_stack, task_map):
                            return True
                    elif dep_id in rec_stack:
                        return True
            
            rec_stack.remove(task_id)
            return False
        
        # Build task map
        task_map = {}
        for task in tasks:
            task_id = task.get('id')
            if task_id:
                task_map[task_id] = task
        
        visited = set()
        problematic_tasks = []
        
        for task in tasks:
            task_id = task.get('id')
            if task_id and task_id not in visited:
                rec_stack = set()
                if has_cycle(task_id, visited, rec_stack, task_map):
                    problematic_tasks.append(task_id)
        
        return problematic_tasks
    
    def calculate_priority_score(self, task, all_tasks):
        """
        Calculate overall priority score using weighted factors.
        """
        task_id = task.get('id', 0)
        
        # Calculate individual scores
        urgency = self.calculate_urgency_score(task.get('due_date'))
        importance = float(task.get('importance', 5))
        effort = self.calculate_effort_score(task.get('estimated_hours', 4))
        dependency = self.calculate_dependency_score(task_id, all_tasks)
        
        # Apply weights
        weighted_score = (
            urgency * self.weights['urgency'] +
            importance * self.weights['importance'] +
            effort * self.weights['effort'] +
            dependency * self.weights['dependency']
        )
        
        # Normalize to 0-100 scale
        priority_score = (weighted_score / 10) * 100
        
        return priority_score, {
            'urgency': round(urgency, 2),
            'importance': importance,
            'effort': round(effort, 2),
            'dependency': round(dependency, 2)
        }
    
    def get_priority_level(self, score):
        """Categorize priority score into levels."""
        if score >= 75:
            return 'High'
        elif score >= 50:
            return 'Medium'
        else:
            return 'Low'
    
    def generate_explanation(self, task, scores, priority_level):
        """Generate human-readable explanation for the priority score."""
        explanations = []
        
        # Urgency explanation
        try:
            due_date = date.fromisoformat(task['due_date']) if isinstance(task['due_date'], str) else task['due_date']
            days_until = (due_date - date.today()).days
            
            if days_until < 0:
                explanations.append(f"⚠️ OVERDUE by {abs(days_until)} days")
            elif days_until == 0:
                explanations.append("📅 Due TODAY")
            elif days_until == 1:
                explanations.append("📅 Due TOMORROW")
            elif days_until <= 7:
                explanations.append(f"📅 Due in {days_until} days")
        except:
            pass
        
        # Importance explanation
        importance = task.get('importance', 5)
        if importance >= 8:
            explanations.append(f"⭐ High importance ({importance}/10)")
        elif importance <= 3:
            explanations.append(f"Low importance ({importance}/10)")
        
        # Effort explanation
        hours = task.get('estimated_hours', 0)
        if hours < 2:
            explanations.append(f"⚡ Quick win ({hours}h)")
        elif hours > 10:
            explanations.append(f"🏋️ Long task ({hours}h)")
        
        # Dependency explanation
        if scores['dependency'] > 6:
            explanations.append("🔗 Blocks other tasks")
        
        if not explanations:
            explanations.append("Standard priority task")
        
        return " | ".join(explanations)
    
    def score_tasks(self, tasks):
        """
        Score and sort all tasks.
        Returns sorted list with scores and explanations.
        """
        # Detect circular dependencies
        circular = self.detect_circular_dependencies(tasks)
        if circular:
            print(f"Warning: Circular dependencies detected in tasks: {circular}")
        
        scored_tasks = []
        
        for task in tasks:
            score, factor_scores = self.calculate_priority_score(task, tasks)
            priority_level = self.get_priority_level(score)
            explanation = self.generate_explanation(task, factor_scores, priority_level)
            
            scored_task = {
                **task,
                'priority_score': round(score, 2),
                'priority_level': priority_level,
                'explanation': explanation,
                'factor_scores': factor_scores
            }
            scored_tasks.append(scored_task)
        
        # Sort by priority score (highest first)
        scored_tasks.sort(key=lambda x: x['priority_score'], reverse=True)
        
        return scored_tasks
    
    def get_top_suggestions(self, tasks, limit=3):
        """
        Get top N task suggestions with detailed explanations.
        """
        scored_tasks = self.score_tasks(tasks)
        top_tasks = scored_tasks[:limit]
        
        suggestions = []
        for i, task in enumerate(top_tasks, 1):
            suggestion = {
                **task,
                'rank': i,
                'suggestion_reason': self._generate_suggestion_reason(task, i)
            }
            suggestions.append(suggestion)
        
        return suggestions
    
    def _generate_suggestion_reason(self, task, rank):
        """Generate detailed reason for suggesting this task."""
        reasons = [f"Ranked #{rank} based on {self.strategy.replace('_', ' ')} strategy."]
        
        score = task['priority_score']
        if score >= 85:
            reasons.append("Critical priority - should be addressed immediately.")
        elif score >= 70:
            reasons.append("High priority - recommend working on this today.")
        else:
            reasons.append("Important task to complete soon.")
        
        return " ".join(reasons)