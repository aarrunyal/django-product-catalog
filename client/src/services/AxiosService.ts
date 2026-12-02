import axios, { type AxiosError, type AxiosInstance, type AxiosRequestConfig } from 'axios'

/**
 * Owns the app's axios instance. The Orval-generated client reaches it through
 * `apiClient` below; stores call the generated functions, never this class.
 */
export class AxiosService {
  private readonly client: AxiosInstance

  constructor(baseURL: string = import.meta.env.VITE_API_BASE_URL) {
    // `indexes: null` sends arrays as `tags=a&tags=b` (what Django's `getlist` reads)
    // instead of axios's default `tags[]=a&tags[]=b`.
    this.client = axios.create({ baseURL, paramsSerializer: { indexes: null } })
  }

  /** Sends the request and resolves to the typed response body. */
  request<T>(config: AxiosRequestConfig, options?: AxiosRequestConfig): Promise<T> {
    return this.client.request<T>({ ...config, ...options }).then(({ data }) => data)
  }
}

export const axiosService = new AxiosService()

// Orval mutator (orval.config.ts → override.mutator): every generated function calls this.
export const apiClient = <T>(
  config: AxiosRequestConfig,
  options?: AxiosRequestConfig,
): Promise<T> => axiosService.request<T>(config, options)

export type ErrorType<Error> = AxiosError<Error>

export type BodyType<BodyData> = BodyData
