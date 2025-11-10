import axios from 'axios';

const API_URL = 'http://localhost:8000/todos';

const getTodos = async (token: string) => {
    const response = await axios.get(API_URL, {
        headers: { Authorization: `Bearer ${token}` },
    });
    return response.data;
};

const createTodo = async (todo: { title: string; description?: string }, token: string) => {
    const response = await axios.post(API_URL, todo, {
        headers: { Authorization: `Bearer ${token}` },
    });
    return response.data;
};

const updateTodo = async (id: number, todo: { title?: string; description?: string; completed?: boolean }, token: string) => {
    const response = await axios.put(`${API_URL}/${id}`, todo, {
        headers: { Authorization: `Bearer ${token}` },
    });
    return response.data;
};

const deleteTodo = async (id: number, token: string) => {
    await axios.delete(`${API_URL}/${id}`, {
        headers: { Authorization: `Bearer ${token}` },
    });
};

export { getTodos, createTodo, updateTodo, deleteTodo };