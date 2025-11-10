import axios, { AxiosInstance, AxiosResponse, AxiosError } from 'axios';
import { AuthResponse, LoginCredentials, RegisterCredentials, ApiError } from '../types/auth';

class ApiService {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: 'http://localhost:8000',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    this.setupInterceptors();
  }

  private setupInterceptors(): void {
    // Request interceptor to add auth token
    this.client.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('authToken');
        console.log('🔐 [API] Token from localStorage:', token);
        
        if (token && config.headers) {
          config.headers.Authorization = `Bearer ${token}`;
          console.log('✅ [API] Authorization header set for:', config.url);
        }
        return config;
      },
      (error: AxiosError) => {
        console.error('❌ [API] Request interceptor error:', error);
        return Promise.reject(error);
      }
    );

    // Response interceptor to handle errors
    this.client.interceptors.response.use(
      (response: AxiosResponse) => response,
      (error: AxiosError) => {
        console.error('❌ [API] Response error:', {
          url: error.config?.url,
          status: error.response?.status,
          data: error.response?.data,
        });
        
        const apiError: ApiError = {
          message: (error.response?.data as any)?.detail || 
                   (error.response?.data as any)?.message || 
                   error.message || 
                   'An error occurred',
          status: error.response?.status || 500,
        };
        return Promise.reject(apiError);
      }
    );
  }

  async register(credentials: RegisterCredentials): Promise<AuthResponse> {
    console.log('👤 [API] Registering user:', credentials.username);
    const response: AxiosResponse<{ access_token: string }> = await this.client.post('/register', credentials);
    
    // The backend returns { access_token: "jwt_token" }
    const token = response.data.access_token;
    console.log('✅ [API] Registration successful, token received');
    
    return {
      token: token,
      user: {
        id: '1', 
        username: credentials.username,
        email: credentials.email
      }
    };
  }

  async login(credentials: LoginCredentials): Promise<AuthResponse> {
    console.log('🔑 [API] Logging in user:', credentials.username);
    
    
    const formData = new FormData();
    formData.append('username', credentials.username);
    formData.append('password', credentials.password);
    
    const response: AxiosResponse<{ access_token: string }> = await this.client.post('/login', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
    
    // backend returns { access_token: "jwt_token" }
    const token = response.data.access_token;
    console.log('✅ [API] Login successful, token received');
    
    return {
      token: token,
      user: {
        id: '1', 
        username: credentials.username,
        email: '' 
      }
    };
  }

  async protectedEndpoint(): Promise<{ message: string }> {
    console.log('🛡️ [API] Accessing protected endpoint');
    const response: AxiosResponse<any> = await this.client.get('/protected');
    
    // This section handles different response formats from protected endpoint
    if (response.data.message) {
      return { message: response.data.message };
    } else {
      return { message: JSON.stringify(response.data) };
    }
  }
}

export const apiService = new ApiService();