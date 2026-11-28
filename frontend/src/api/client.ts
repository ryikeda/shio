import createClient from "openapi-fetch";
import type { paths } from "./schema";

/** Typed API client — every path, param and response comes from the generated schema. */
export const api = createClient<paths>({ baseUrl: "" });

export class ApiError extends Error {
  status: number;

  constructor(error: unknown, response: Response) {
    const detail =
      typeof error === "object" && error !== null && "detail" in error
        ? String((error as { detail: unknown }).detail)
        : response.statusText;
    super(detail);
    this.name = "ApiError";
    this.status = response.status;
  }
}

type ApiResponse<T> = { data?: T; error?: unknown; response: Response };

/** Convert openapi-fetch's result union into resolve-or-throw for TanStack Query. */
export async function unwrap<T>(promise: Promise<ApiResponse<T>>): Promise<T> {
  const { data, error, response } = await promise;
  if (error !== undefined) throw new ApiError(error, response);
  return data as T;
}
