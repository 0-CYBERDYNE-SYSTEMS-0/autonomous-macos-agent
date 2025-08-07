"""
TodoWrite Tool for Task Management and Progress Tracking
Enables the autonomous agent to create, update, and manage todos for sustained operation
"""

import json
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime
import uuid

class TodoWriteTool:
    """Todo management tool for autonomous task persistence"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.enabled = config.get('enabled', True)
        
        # Todo storage
        self.todos_file = Path("data/agent_todos.json")
        self.todos_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize with empty todos if file doesn't exist
        if not self.todos_file.exists():
            self._save_todos([])
    
    def is_enabled(self) -> bool:
        """Check if tool is enabled"""
        return self.enabled
    
    def execute(self, action: str, **kwargs) -> Dict[str, Any]:
        """Execute todo management action"""
        if not self.is_enabled():
            return {'status': 'disabled', 'message': 'TodoWrite tool is disabled'}
        
        try:
            if action == 'create_todos':
                return self._create_todos(**kwargs)
            elif action == 'update_todo':
                return self._update_todo(**kwargs)
            elif action == 'get_todos':
                return self._get_todos(**kwargs)
            elif action == 'complete_todo':
                return self._complete_todo(**kwargs)
            elif action == 'add_todo':
                return self._add_todo(**kwargs)
            elif action == 'delete_todo':
                return self._delete_todo(**kwargs)
            else:
                return {
                    'status': 'error',
                    'message': f'Unknown action: {action}',
                    'available_actions': [
                        'create_todos', 'update_todo', 'get_todos', 
                        'complete_todo', 'add_todo', 'delete_todo'
                    ]
                }
        except Exception as e:
            self.logger.error(f"Error executing TodoWrite.{action}: {e}")
            return {'status': 'error', 'message': str(e)}
    
    def _create_todos(self, todos: List[Dict[str, Any]], **kwargs) -> Dict[str, Any]:
        """Create new todo list (replaces existing)"""
        try:
            # Validate todo structure
            validated_todos = []
            for todo in todos:
                validated_todo = {
                    'id': todo.get('id', str(uuid.uuid4())),
                    'content': todo['content'],
                    'status': todo.get('status', 'pending'),
                    'created_at': datetime.now().isoformat(),
                    'updated_at': datetime.now().isoformat(),
                    'priority': todo.get('priority', 'medium'),
                    'category': todo.get('category', 'general'),
                    'estimated_effort': todo.get('estimated_effort', 'medium')
                }
                validated_todos.append(validated_todo)
            
            self._save_todos(validated_todos)
            
            return {
                'status': 'success',
                'message': f'Created {len(validated_todos)} todos',
                'todos_created': len(validated_todos),
                'todos': validated_todos
            }
        except KeyError as e:
            return {'status': 'error', 'message': f'Missing required field: {e}'}
    
    def _add_todo(self, content: str, **kwargs) -> Dict[str, Any]:
        """Add a single todo to existing list"""
        try:
            todos = self._load_todos()
            
            new_todo = {
                'id': str(uuid.uuid4()),
                'content': content,
                'status': kwargs.get('status', 'pending'),
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat(),
                'priority': kwargs.get('priority', 'medium'),
                'category': kwargs.get('category', 'general'),
                'estimated_effort': kwargs.get('estimated_effort', 'medium')
            }
            
            todos.append(new_todo)
            self._save_todos(todos)
            
            return {
                'status': 'success',
                'message': f'Added todo: {content}',
                'todo_added': new_todo,
                'total_todos': len(todos)
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def _update_todo(self, todo_id: str, **kwargs) -> Dict[str, Any]:
        """Update existing todo"""
        try:
            todos = self._load_todos()
            
            # Find todo by ID
            todo_index = None
            for i, todo in enumerate(todos):
                if todo['id'] == todo_id:
                    todo_index = i
                    break
            
            if todo_index is None:
                return {'status': 'error', 'message': f'Todo with ID {todo_id} not found'}
            
            # Update todo
            todo = todos[todo_index]
            if 'content' in kwargs:
                todo['content'] = kwargs['content']
            if 'status' in kwargs:
                todo['status'] = kwargs['status']
            if 'priority' in kwargs:
                todo['priority'] = kwargs['priority']
            if 'category' in kwargs:
                todo['category'] = kwargs['category']
            
            todo['updated_at'] = datetime.now().isoformat()
            
            self._save_todos(todos)
            
            return {
                'status': 'success',
                'message': f'Updated todo: {todo["content"]}',
                'todo_updated': todo
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def _complete_todo(self, todo_id: str, **kwargs) -> Dict[str, Any]:
        """Mark todo as completed"""
        return self._update_todo(todo_id, status='completed')
    
    def _delete_todo(self, todo_id: str, **kwargs) -> Dict[str, Any]:
        """Delete a todo"""
        try:
            todos = self._load_todos()
            
            # Find and remove todo
            original_count = len(todos)
            todos = [todo for todo in todos if todo['id'] != todo_id]
            
            if len(todos) == original_count:
                return {'status': 'error', 'message': f'Todo with ID {todo_id} not found'}
            
            self._save_todos(todos)
            
            return {
                'status': 'success',
                'message': f'Deleted todo with ID {todo_id}',
                'remaining_todos': len(todos)
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def _get_todos(self, **kwargs) -> Dict[str, Any]:
        """Get current todo list"""
        try:
            todos = self._load_todos()
            
            # Filter by status if specified
            status_filter = kwargs.get('status')
            if status_filter:
                todos = [todo for todo in todos if todo['status'] == status_filter]
            
            # Filter by category if specified
            category_filter = kwargs.get('category')
            if category_filter:
                todos = [todo for todo in todos if todo['category'] == category_filter]
            
            return {
                'status': 'success',
                'message': f'Retrieved {len(todos)} todos',
                'todos': todos,
                'total_todos': len(todos),
                'summary': self._generate_summary(todos)
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def _generate_summary(self, todos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary statistics for todos"""
        if not todos:
            return {'total': 0, 'pending': 0, 'in_progress': 0, 'completed': 0}
        
        status_counts = {}
        priority_counts = {}
        category_counts = {}
        
        for todo in todos:
            # Count by status
            status = todo['status']
            status_counts[status] = status_counts.get(status, 0) + 1
            
            # Count by priority
            priority = todo['priority']
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
            
            # Count by category
            category = todo['category']
            category_counts[category] = category_counts.get(category, 0) + 1
        
        return {
            'total': len(todos),
            'by_status': status_counts,
            'by_priority': priority_counts,
            'by_category': category_counts
        }
    
    def _load_todos(self) -> List[Dict[str, Any]]:
        """Load todos from file"""
        try:
            with open(self.todos_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_todos(self, todos: List[Dict[str, Any]]):
        """Save todos to file"""
        with open(self.todos_file, 'w') as f:
            json.dump(todos, f, indent=2)
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Get tool capabilities information"""
        return {
            'name': 'TodoWrite',
            'description': 'Task management and progress tracking for sustained autonomous operation',
            'actions': [
                {
                    'name': 'create_todos',
                    'description': 'Create new todo list from array of todo objects',
                    'parameters': ['todos']
                },
                {
                    'name': 'add_todo',
                    'description': 'Add single todo to existing list',
                    'parameters': ['content', 'status?', 'priority?', 'category?']
                },
                {
                    'name': 'update_todo',
                    'description': 'Update existing todo by ID',
                    'parameters': ['todo_id', 'content?', 'status?', 'priority?', 'category?']
                },
                {
                    'name': 'complete_todo',
                    'description': 'Mark todo as completed',
                    'parameters': ['todo_id']
                },
                {
                    'name': 'get_todos',
                    'description': 'Get current todos with optional filters',
                    'parameters': ['status?', 'category?']
                },
                {
                    'name': 'delete_todo',
                    'description': 'Delete todo by ID',
                    'parameters': ['todo_id']
                }
            ],
            'categories': ['wealth_creation', 'market_analysis', 'system_optimization', 'research', 'automation'],
            'priorities': ['high', 'medium', 'low'],
            'statuses': ['pending', 'in_progress', 'completed', 'blocked', 'cancelled']
        }