import React, { useEffect, useState } from 'react';
import { getTodos, createTodo, updateTodo, deleteTodo } from '../services/todoService';

interface Todo {
    id: number;
    title: string;
    description?: string;
    completed: boolean;
}

const TodoList: React.FC<{ token: string }> = ({ token }) => {
    const [todos, setTodos] = useState<Todo[]>([]);
    const [newTodo, setNewTodo] = useState<{ title: string; description?: string }>({ title: '', description: '' });

    useEffect(() => {
        const fetchTodos = async () => {
            const fetchedTodos = await getTodos(token);
            setTodos(fetchedTodos);
        };
        fetchTodos();
    }, [token]);

    const handleAddTodo = async () => {
        const createdTodo = await createTodo(newTodo, token);
        setTodos([...todos, createdTodo]);
        setNewTodo({ title: '', description: '' });
    };

    const handleUpdateTodo = async (id: number) => {
        const updatedTodo = await updateTodo(id, { completed: true }, token);
        setTodos(todos.map(todo => (todo.id === id ? updatedTodo : todo)));
    };

    const handleDeleteTodo = async (id: number) => {
        await deleteTodo(id, token);
        setTodos(todos.filter(todo => todo.id !== id));
    };

    return (
        <div>
            <h2>Todo List</h2>
            <input
                type="text"
                value={newTodo.title}
                onChange={(e) => setNewTodo({ ...newTodo, title: e.target.value })}
                placeholder="Todo Title"
            />
            <input
                type="text"
                value={newTodo.description}
                onChange={(e) => setNewTodo({ ...newTodo, description: e.target.value })}
                placeholder="Todo Description"
            />
            <button onClick={handleAddTodo}>Add Todo</button>

            <ul>
                {todos.map(todo => (
                    <li key={todo.id}>
                        <span>{todo.title} {todo.completed ? '(Completed)' : ''}</span>
                        <button onClick={() => handleUpdateTodo(todo.id)}>Complete</button>
                        <button onClick={() => handleDeleteTodo(todo.id)}>Delete</button>
                    </li>
                ))}
            </ul>
        </div>
    );
};

export default TodoList;