#!/usr/bin/env python3
"""
Sample Gradio MCP Server
========================

This is a complete example of how to create a Gradio application that serves as an MCP server.
This example creates a "Task Manager" service that can be used as an NPC addon in the MMORPG.

Key Features:
- Full MCP server implementation with Gradio
- RESTful API endpoints for MCP communication
- Gradio web interface for direct interaction
- Error handling and validation
- Proper MCP protocol responses

Usage:
1. Run this file: python sample_gradio_mcp_server.py
2. Access web interface at: http://localhost:7860
3. Use MCP client to connect to: http://localhost:7860/gradio_api/mcp/sse
"""

import gradio as gr
import json
import time
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

# ============================================================================
# DATA MODELS
# ============================================================================

@dataclass
class Task:
    id: str
    title: str
    description: str
    status: str  # "pending", "in_progress", "completed"
    priority: str  # "low", "medium", "high"
    created_at: float
    due_date: Optional[float] = None
    completed_at: Optional[float] = None

class TaskManager:
    """Core task management logic"""
    
    def __init__(self):
        self.tasks: Dict[str, Task] = {}
        self.task_counter = 0
    
    def create_task(self, title: str, description: str = "", priority: str = "medium", due_date: Optional[str] = None) -> Dict[str, Any]:
        """Create a new task"""
        if not title.strip():
            return {"error": "Task title cannot be empty"}
        
        task_id = f"task_{int(time.time())}_{self.task_counter}"
        self.task_counter += 1
        
        due_timestamp = None
        if due_date:
            try:
                # Simple date parsing (format: YYYY-MM-DD)
                due_timestamp = datetime.strptime(due_date, "%Y-%m-%d").timestamp()
            except ValueError:
                return {"error": "Invalid date format. Use YYYY-MM-DD"}
        
        task = Task(
            id=task_id,
            title=title.strip(),
            description=description.strip(),
            status="pending",
            priority=priority.lower(),
            created_at=time.time(),
            due_date=due_timestamp
        )
        
        self.tasks[task_id] = task
        
        return {
            "success": True,
            "task_id": task_id,
            "message": f"Task '{title}' created successfully!",
            "task": asdict(task)
        }
    
    def list_tasks(self, status_filter: Optional[str] = None) -> Dict[str, Any]:
        """List all tasks or filter by status"""
        tasks = list(self.tasks.values())
        
        if status_filter:
            tasks = [t for t in tasks if t.status == status_filter.lower()]
        
        # Sort by priority and creation date
        priority_order = {"high": 0, "medium": 1, "low": 2}
        tasks.sort(key=lambda t: (priority_order.get(t.priority, 2), t.created_at))
        
        return {
            "success": True,
            "count": len(tasks),
            "tasks": [asdict(task) for task in tasks]
        }
    
    def update_task_status(self, task_id: str, new_status: str) -> Dict[str, Any]:
        """Update task status"""
        if task_id not in self.tasks:
            return {"error": f"Task {task_id} not found"}
        
        valid_statuses = ["pending", "in_progress", "completed"]
        if new_status.lower() not in valid_statuses:
            return {"error": f"Invalid status. Must be one of: {', '.join(valid_statuses)}"}
        
        task = self.tasks[task_id]
        old_status = task.status
        task.status = new_status.lower()
        
        if new_status.lower() == "completed":
            task.completed_at = time.time()
        
        return {
            "success": True,
            "message": f"Task '{task.title}' status changed from '{old_status}' to '{new_status}'",
            "task": asdict(task)
        }
    
    def delete_task(self, task_id: str) -> Dict[str, Any]:
        """Delete a task"""
        if task_id not in self.tasks:
            return {"error": f"Task {task_id} not found"}
        
        task = self.tasks.pop(task_id)
        return {
            "success": True,
            "message": f"Task '{task.title}' deleted successfully"
        }
    
    def get_task_stats(self) -> Dict[str, Any]:
        """Get task statistics"""
        total = len(self.tasks)
        completed = len([t for t in self.tasks.values() if t.status == "completed"])
        in_progress = len([t for t in self.tasks.values() if t.status == "in_progress"])
        pending = len([t for t in self.tasks.values() if t.status == "pending"])
        
        # Overdue tasks
        current_time = time.time()
        overdue = len([
            t for t in self.tasks.values() 
            if t.due_date and t.due_date < current_time and t.status != "completed"
        ])
        
        return {
            "success": True,
            "stats": {
                "total_tasks": total,
                "completed": completed,
                "in_progress": in_progress,
                "pending": pending,
                "overdue": overdue,
                "completion_rate": round((completed / total * 100) if total > 0 else 0, 1)
            }
        }

# Global task manager instance
task_manager = TaskManager()

# ============================================================================
# MCP TOOLS DEFINITION
# ============================================================================

def mcp_create_task(title: str, description: str = "", priority: str = "medium", due_date: str = "") -> str:
    """
    Create a new task in the task manager.
    
    Args:
        title: Task title (required)
        description: Detailed task description (optional)
        priority: Task priority - low, medium, or high (default: medium)
        due_date: Due date in YYYY-MM-DD format (optional)
    
    Returns:
        JSON string with task creation result
    """
    result = task_manager.create_task(
        title=title,
        description=description,
        priority=priority,
        due_date=due_date if due_date else None
    )
    return json.dumps(result, indent=2)

def mcp_list_tasks(status_filter: str = "") -> str:
    """
    List all tasks or filter by status.
    
    Args:
        status_filter: Filter by status - pending, in_progress, or completed (optional)
    
    Returns:
        JSON string with list of tasks
    """
    result = task_manager.list_tasks(status_filter if status_filter else None)
    return json.dumps(result, indent=2)

def mcp_update_task_status(task_id: str, new_status: str) -> str:
    """
    Update the status of an existing task.
    
    Args:
        task_id: ID of the task to update
        new_status: New status - pending, in_progress, or completed
    
    Returns:
        JSON string with update result
    """
    result = task_manager.update_task_status(task_id, new_status)
    return json.dumps(result, indent=2)

def mcp_delete_task(task_id: str) -> str:
    """
    Delete a task from the task manager.
    
    Args:
        task_id: ID of the task to delete
    
    Returns:
        JSON string with deletion result
    """
    result = task_manager.delete_task(task_id)
    return json.dumps(result, indent=2)

def mcp_get_task_stats() -> str:
    """
    Get task statistics and completion metrics.
    
    Returns:
        JSON string with task statistics
    """
    result = task_manager.get_task_stats()
    return json.dumps(result, indent=2)

# ============================================================================
# GRADIO INTERFACE
# ============================================================================

def create_task_interface():
    """Create the Gradio interface for the Task Manager MCP Server"""
    
    with gr.Blocks(
        title="Task Manager MCP Server",
        theme=gr.themes.Soft(),
        css="""
        .task-card { 
            border: 1px solid #ddd; 
            border-radius: 8px; 
            padding: 15px; 
            margin: 10px 0; 
            background: #f9f9f9; 
        }
        .high-priority { border-left: 4px solid #ff4444; }
        .medium-priority { border-left: 4px solid #ffaa00; }
        .low-priority { border-left: 4px solid #44aa44; }
        """
    ) as demo:
        
        gr.Markdown("""
        # 📋 Task Manager MCP Server
        
        **MCP Endpoint:** `http://localhost:7860/gradio_api/mcp/sse`
        
        This server provides task management capabilities via MCP protocol.
        Perfect for integration as an NPC addon in games or other applications!
        
        ## Available MCP Tools:
        - `mcp_create_task` - Create new tasks
        - `mcp_list_tasks` - List and filter tasks  
        - `mcp_update_task_status` - Update task progress
        - `mcp_delete_task` - Remove tasks
        - `mcp_get_task_stats` - Get statistics
        """)
        
        with gr.Tabs():
            # Create Task Tab
            with gr.Tab("➕ Create Task"):
                with gr.Row():
                    task_title = gr.Textbox(
                        label="Task Title",
                        placeholder="Enter task title...",
                        scale=2
                    )
                    priority = gr.Dropdown(
                        choices=["low", "medium", "high"],
                        value="medium",
                        label="Priority",
                        scale=1
                    )
                
                task_description = gr.Textbox(
                    label="Description",
                    placeholder="Detailed task description...",
                    lines=3
                )
                
                due_date = gr.Textbox(
                    label="Due Date (YYYY-MM-DD)",
                    placeholder="2024-12-31",
                    value=""
                )
                
                create_btn = gr.Button("Create Task", variant="primary")
                create_result = gr.JSON(label="Result")
                
                def handle_create_task(title, desc, prio, due):
                    result = task_manager.create_task(title, desc, prio, due if due else None)
                    return result
                
                create_btn.click(
                    handle_create_task,
                    inputs=[task_title, task_description, priority, due_date],
                    outputs=[create_result]
                )
            
            # View Tasks Tab
            with gr.Tab("📋 View Tasks"):
                with gr.Row():
                    status_filter = gr.Dropdown(
                        choices=["", "pending", "in_progress", "completed"],
                        value="",
                        label="Filter by Status",
                        scale=1
                    )
                    refresh_btn = gr.Button("🔄 Refresh", scale=1)
                
                tasks_display = gr.JSON(label="Tasks")
                
                def handle_list_tasks(status_filter_val):
                    result = task_manager.list_tasks(status_filter_val if status_filter_val else None)
                    return result
                
                refresh_btn.click(
                    handle_list_tasks,
                    inputs=[status_filter],
                    outputs=[tasks_display]
                )
                
                status_filter.change(
                    handle_list_tasks,
                    inputs=[status_filter],
                    outputs=[tasks_display]
                )
            
            # Update Task Tab
            with gr.Tab("✏️ Update Task"):
                update_task_id = gr.Textbox(
                    label="Task ID",
                    placeholder="task_1234567890_0"
                )
                
                new_status = gr.Dropdown(
                    choices=["pending", "in_progress", "completed"],
                    label="New Status",
                    value="in_progress"
                )
                
                update_btn = gr.Button("Update Status", variant="primary")
                update_result = gr.JSON(label="Result")
                
                def handle_update_status(task_id, status):
                    result = task_manager.update_task_status(task_id, status)
                    return result
                
                update_btn.click(
                    handle_update_status,
                    inputs=[update_task_id, new_status],
                    outputs=[update_result]
                )
            
            # Statistics Tab
            with gr.Tab("📊 Statistics"):
                stats_btn = gr.Button("📈 Get Current Stats", variant="primary")
                stats_display = gr.JSON(label="Task Statistics")
                
                def handle_get_stats():
                    result = task_manager.get_task_stats()
                    return result
                
                stats_btn.click(
                    handle_get_stats,
                    outputs=[stats_display]
                )
            
            # MCP Testing Tab
            with gr.Tab("🔌 MCP Testing"):
                gr.Markdown("""
                ## Test MCP Functions
                
                Use this tab to test the MCP functions that will be available to external clients.
                """)
                
                with gr.Group():
                    gr.Markdown("### Test mcp_create_task")
                    with gr.Row():
                        test_title = gr.Textbox(label="Title", value="Test Task")
                        test_desc = gr.Textbox(label="Description", value="This is a test task")
                        test_priority = gr.Dropdown(choices=["low", "medium", "high"], value="medium", label="Priority")
                    
                    test_create_btn = gr.Button("Test Create")
                    test_create_result = gr.Textbox(label="MCP Response", lines=10)
                    
                    test_create_btn.click(
                        lambda t, d, p: mcp_create_task(t, d, p),
                        inputs=[test_title, test_desc, test_priority],
                        outputs=[test_create_result]
                    )
                
                with gr.Group():
                    gr.Markdown("### Test mcp_list_tasks")
                    test_filter = gr.Dropdown(choices=["", "pending", "in_progress", "completed"], value="", label="Status Filter")
                    test_list_btn = gr.Button("Test List")
                    test_list_result = gr.Textbox(label="MCP Response", lines=10)
                    
                    test_list_btn.click(
                        lambda f: mcp_list_tasks(f),
                        inputs=[test_filter],
                        outputs=[test_list_result]
                    )
                
                with gr.Group():
                    gr.Markdown("### Test mcp_get_task_stats")
                    test_stats_btn = gr.Button("Test Stats")
                    test_stats_result = gr.Textbox(label="MCP Response", lines=10)
                    
                    test_stats_btn.click(
                        lambda: mcp_get_task_stats(),
                        outputs=[test_stats_result]
                    )
        
        # Auto-refresh stats on page load
        demo.load(
            lambda: task_manager.get_task_stats(),
            outputs=[stats_display]
        )
    
    return demo

# ============================================================================
# MAIN APPLICATION
# ============================================================================

if __name__ == "__main__":
    print("🚀 Starting Task Manager MCP Server...")
    print("=" * 60)
    print("✅ Web Interface: http://localhost:7860")
    print("🔌 MCP Endpoint: http://localhost:7860/gradio_api/mcp/sse")
    print("📋 Available MCP Tools:")
    print("   - mcp_create_task")
    print("   - mcp_list_tasks") 
    print("   - mcp_update_task_status")
    print("   - mcp_delete_task")
    print("   - mcp_get_task_stats")
    print("=" * 60)
    
    # Create some sample tasks for demonstration
    task_manager.create_task("Welcome Task", "This is a sample task to get you started!", "high")
    task_manager.create_task("Learn MCP Protocol", "Study the Model Context Protocol documentation", "medium")
    task_manager.create_task("Build NPC Addon", "Create a new NPC addon for the MMORPG", "high")
    
    # Launch the Gradio app with MCP server enabled
    interface = create_task_interface()
    interface.launch(
        debug=True,
        share=False,
        server_port=7860,
        mcp_server=True,  # This enables MCP protocol support
        show_error=True
    )
