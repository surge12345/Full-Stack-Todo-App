import React, { useState, useEffect } from 'react';
import { apiService } from '../services/api';
import { AuthUtils } from '../utils/auth';
import { ApiError } from '../types/auth';
import AddToDoForm from './AddTodoForm';
import ToDoItem from './TodoItem';
import { getTodos, createTodo, updateTodo, deleteTodo } from '../services/todoService';
import './Dashboard.css';
import { LoadingSpinner } from './common/LoadingSpinnner';

interface Todo {
  id: number;
  title: string;
  description?: string;
  completed: boolean;
}

interface DashboardProps {
  onLogout: () => void;
}

export const Dashboard: React.FC<DashboardProps> = ({ onLogout }) => {
  const [protectedData, setProtectedData] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string>('');
  const [todos, setTodos] = useState<Todo[]>([]);
  const token = AuthUtils.getToken();

  useEffect(() => {
    const fetchProtectedData = async (): Promise<void> => {
      try {
        const response = await apiService.protectedEndpoint();
        setProtectedData(response.message);
      } catch (err) {
        const apiError = err as ApiError;
        if (apiError.status === 401) {
          AuthUtils.removeToken();
          onLogout();
        } else {
          setError(apiError.message);
        }
      } finally {
        setIsLoading(false);
      }
    };

    const fetchTodos = async (): Promise<void> => {
      if (token) {
        try {
          const fetchedTodos = await getTodos(token);
          setTodos(fetchedTodos);
        } catch (err) {
          console.error("Error fetching todos:", err);
        }
      }
    };

    fetchProtectedData();
    fetchTodos();
  }, [onLogout, token]);

  const handleAddTodo = async (todo: { title: string; description?: string }) => {
    if (token) {
      const createdTodo = await createTodo(todo, token);
      setTodos([...todos, createdTodo]);
    }
  };

  const handleToggleComplete = async (id: number) => {
    if (token) {
      const todoToUpdate = todos.find(todo => todo.id === id);
      if (todoToUpdate) {
        const updatedTodo = await updateTodo(id, { completed: !todoToUpdate.completed }, token);
        setTodos(todos.map(todo => (todo.id === id ? updatedTodo : todo)));
      }
    }
  };

  const handleDeleteTodo = async (id: number) => {
    if (token) {
      await deleteTodo(id, token);
      setTodos(todos.filter(todo => todo.id !== id));
    }
  };

  const handleLogout = (): void => {
    AuthUtils.removeToken();
    onLogout();
  };

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>Dashboard</h1>
        <button onClick={handleLogout} className="logout-button">
          Logout
        </button>
      </header>

      <main className="dashboard-content">
        {isLoading ? (
          <LoadingSpinner />
        ) : error ? (
          <div className="error-message">{error}</div>
        ) : (
          <div className="protected-content">
            <h2>Protected Data</h2>
            <p>{protectedData}</p>
          </div>
        )}

        <section className="todo-section">
          <h2>My Todos</h2>
          <AddToDoForm onAddTodo={handleAddTodo} />
          <ul className="list-group">
            {todos.map(todo => (
              <ToDoItem
                key={todo.id}
                todo={todo}
                onToggleComplete={handleToggleComplete}
                onDelete={handleDeleteTodo}
              />
            ))}
          </ul>
        </section>
      </main>
    </div>
  );
};