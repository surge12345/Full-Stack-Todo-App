import React from 'react';

interface TodoItemProps {
    todo: { id: number; title: string; completed: boolean };
    onToggleComplete: (id: number) => void;
    onDelete: (id: number) => void;
}

const TodoItem: React.FC<TodoItemProps> = ({ todo, onToggleComplete, onDelete }) => {
    return (
        <li className={`list-group-item ${todo.completed ? 'completed' : ''}`}>
            <span>{todo.title}</span>
            <div className="todo-item-buttons">
    <button
        className="todo-item-button undo"
        onClick={() => onToggleComplete(todo.id)}
        aria-pressed={todo.completed}
    >
        {todo.completed ? 'Undo' : 'Complete'}
    </button>
    <button
        className="todo-item-button delete"
        onClick={() => onDelete(todo.id)}
    >
        Delete
    </button>
</div>
        </li>
    );
};

export default TodoItem;