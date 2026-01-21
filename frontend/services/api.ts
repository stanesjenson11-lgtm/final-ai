/**
 * API client for communicating with the backend
 */

import axios, { AxiosInstance } from 'axios';

class APIClient {
  private client: AxiosInstance;
  private token: string | null = null;

  constructor() {
    this.client = axios.create({
      baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add interceptor for auth token
    this.client.interceptors.request.use((config) => {
      if (this.token) {
        config.headers.Authorization = `Bearer ${this.token}`;
      }
      return config;
    });
  }

  setToken(token: string) {
    this.token = token;
    localStorage.setItem('auth_token', token);
  }

  getToken() {
    return this.token || localStorage.getItem('auth_token');
  }

  clearToken() {
    this.token = null;
    localStorage.removeItem('auth_token');
  }

  // Auth endpoints
  async login(email: string, password: string) {
    const response = await this.client.post('/api/auth/login', {
      email,
      password,
    });
    return response.data;
  }

  async register(email: string, password: string, firstName: string, lastName: string, tenantName: string) {
    const response = await this.client.post('/api/auth/register', {
      email,
      password,
      first_name: firstName,
      last_name: lastName,
      tenant_name: tenantName,
    });
    return response.data;
  }

  // Agent endpoints
  async listAgents() {
    const response = await this.client.get('/api/agents/');
    return response.data;
  }

  async getAgent(agentId: string) {
    const response = await this.client.get(`/api/agents/${agentId}`);
    return response.data;
  }

  async createAgent(data: any) {
    const response = await this.client.post('/api/agents/', data);
    return response.data;
  }

  async updateAgent(agentId: string, data: any) {
    const response = await this.client.put(`/api/agents/${agentId}`, data);
    return response.data;
  }

  async deleteAgent(agentId: string) {
    const response = await this.client.delete(`/api/agents/${agentId}`);
    return response.data;
  }

  async executeAgent(agentId: string, input: string) {
    const response = await this.client.post(`/api/agents/${agentId}/execute`, {
      input_text: input,
    });
    return response.data;
  }

  // Workflow endpoints
  async listWorkflows() {
    const response = await this.client.get('/api/workflows/');
    return response.data;
  }

  async getWorkflow(workflowId: string) {
    const response = await this.client.get(`/api/workflows/${workflowId}`);
    return response.data;
  }

  async createWorkflow(data: any) {
    const response = await this.client.post('/api/workflows/', data);
    return response.data;
  }

  async updateWorkflow(workflowId: string, data: any) {
    const response = await this.client.put(`/api/workflows/${workflowId}`, data);
    return response.data;
  }

  async deleteWorkflow(workflowId: string) {
    const response = await this.client.delete(`/api/workflows/${workflowId}`);
    return response.data;
  }

  async executeWorkflow(workflowId: string) {
    const response = await this.client.post(`/api/workflows/${workflowId}/execute`);
    return response.data;
  }

  // Billing endpoints
  async getUsageStats() {
    const response = await this.client.get('/api/billing/usage');
    return response.data;
  }

  async listInvoices() {
    const response = await this.client.get('/api/billing/invoices');
    return response.data;
  }

  // Health check
  async healthCheck() {
    const response = await this.client.get('/health');
    return response.data;
  }
}

export const apiClient = new APIClient();
