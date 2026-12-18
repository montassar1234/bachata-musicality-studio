import { createHttpApi } from "./http";
import { createMockApi } from "./mock";
import type { StudioApi } from "./types";

export * from "./types";

export const API_BASE_URL: string | undefined = import.meta.env["VITE_API_BASE_URL"] || undefined;
export const USE_MOCKS = import.meta.env["VITE_USE_MOCKS"] === "true";

export const api: StudioApi = USE_MOCKS ? createMockApi() : createHttpApi(API_BASE_URL);
