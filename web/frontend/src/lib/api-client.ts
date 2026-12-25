import axios from 'axios';
import type {
  JobResponse, JobResultResponse, JobStatusResponse, JobSubmission, JobsListResponse,
  PharmacophoreExtractionResult, PharmacophoreToXyzResult, UploadInitResponse,
} from '@/types';

const api = axios.create({ baseURL: process.env.NEXT_PUBLIC_API_BASE_PATH || '/api' });
const part = (value: string) => encodeURIComponent(value);

type InputFiles = {
  files: Array<{ filename: string; size: number; extension: string }>;
};

const uploadBody = (file: File) => {
  const form = new FormData();
  form.append('file', file);
  return form;
};

export const apiClient = {
  async healthCheck(): Promise<boolean> {
    try {
      const { data } = await api.get<{ status: string }>('/health');
      return data.status === 'healthy';
    } catch {
      return false;
    }
  },
  async initUpload(): Promise<UploadInitResponse> {
    return (await api.post<UploadInitResponse>('/upload/init')).data;
  },
  async uploadFile(token: string, file: File): Promise<{ filename: string; size: number; upload_token: string }> {
    return (await api.post(`/upload/${part(token)}`, uploadBody(file))).data;
  },
  async extractPharmacophore(file: File): Promise<PharmacophoreExtractionResult> {
    return (await api.post<PharmacophoreExtractionResult>('/extract-pharmacophore', uploadBody(file))).data;
  },
  async pharmacophoreToXyz(
    pharmacophores: Array<{ type: string; position: [number, number, number] }>,
    selectedIndices: number[], center: boolean,
  ): Promise<PharmacophoreToXyzResult> {
    return (await api.post<PharmacophoreToXyzResult>('/pharmacophore-to-xyz', {
      pharmacophores, selected_indices: selectedIndices, center,
    })).data;
  },
  async submitJob(job: JobSubmission): Promise<JobResponse> {
    return (await api.post<JobResponse>('/sample', job)).data;
  },
  async listJobs(): Promise<JobsListResponse> {
    return (await api.get<JobsListResponse>('/jobs')).data;
  },
  async getJobStatus(jobId: string): Promise<JobStatusResponse> {
    return (await api.get<JobStatusResponse>(`/status/${part(jobId)}`)).data;
  },
  async getJobResult(jobId: string): Promise<JobResultResponse> {
    return (await api.get<JobResultResponse>(`/result/${part(jobId)}`)).data;
  },
  async listInputFiles(jobId: string): Promise<InputFiles> {
    return (await api.get<InputFiles>(`/inputs/${part(jobId)}`)).data;
  },
  async downloadInputFile(jobId: string, filename: string): Promise<Blob> {
    return (await api.get<Blob>(`/download/${part(jobId)}/inputs/${part(filename)}`, { responseType: 'blob' })).data;
  },
  async downloadFile(jobId: string, filename: string): Promise<Blob> {
    return (await api.get<Blob>(`/download/${part(jobId)}/${part(filename)}`, { responseType: 'blob' })).data;
  },
  async downloadAllOutputs(jobId: string): Promise<Blob> {
    return (await api.get<Blob>(`/download/${part(jobId)}/all`, { responseType: 'blob' })).data;
  },
  async getInteractionDiagram(jobId: string, filename: string): Promise<string> {
    return (await api.get<string>(`/interaction-diagram/${part(jobId)}/${part(filename)}`, { responseType: 'text' })).data;
  },
};
