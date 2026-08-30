/**
 * API Error Normalization Layer
 * 
 * Safely extracts user-friendly error messages from any API response,
 * including FastAPI / Pydantic validation errors (which return arrays of
 * {type, loc, msg, input, ctx} objects) and standard HTTP/network errors.
 */

export interface FormattedError {
  message: string;
  fieldErrors?: Record<string, string>;
  raw?: any;
}

export function formatApiError(error: any, fallbackMessage: string = "An unexpected error occurred. Please try again."): string {
  if (!error) return fallbackMessage;

  // 1. If it's already a clean string
  if (typeof error === "string") return error;

  // Log complete error to console for developer observability
  if (typeof window !== "undefined" && process.env.NODE_ENV !== "production") {
    console.warn("[API Error Formatter Debug]:", error);
  }

  // 2. Axios Response Error
  const responseData = error.response?.data;
  if (responseData) {
    // A. FastAPI / Pydantic detail field
    const detail = responseData.detail;

    // detail is a string
    if (typeof detail === "string") {
      return detail;
    }

    // detail is an array of Pydantic validation errors: [{ type, loc, msg, input, ctx }]
    if (Array.isArray(detail) && detail.length > 0) {
      const messages = detail.map((errItem) => {
        if (typeof errItem === "string") return errItem;
        if (errItem && typeof errItem === "object") {
          const field = Array.isArray(errItem.loc) ? errItem.loc[errItem.loc.length - 1] : "";
          const msg = errItem.msg || "Invalid value";
          // Make field names human friendly (e.g. business_type_key -> Business Type)
          if (field && typeof field === "string" && field !== "body") {
            const formattedField = field.replace(/_/g, " ").replace(/\b\w/g, (l) => l.toUpperCase());
            return `${formattedField}: ${msg}`;
          }
          return msg;
        }
        return "Validation error";
      });
      return messages.join(". ");
    }

    // detail is an object with message or error
    if (detail && typeof detail === "object") {
      if (typeof detail.message === "string") return detail.message;
      if (typeof detail.msg === "string") return detail.msg;
      if (typeof detail.error === "string") return detail.error;
    }

    // responseData has message or error directly
    if (typeof responseData.message === "string") return responseData.message;
    if (typeof responseData.error === "string") return responseData.error;
  }

  // 3. Standard JS Error
  if (error.message && typeof error.message === "string") {
    if (error.message === "Network Error") {
      return "Unable to connect to the server. Please check your internet connection.";
    }
    if (error.code === "ECONNABORTED" || error.message.includes("timeout")) {
      return "Request timed out. Please try again.";
    }
    return error.message;
  }

  return fallbackMessage;
}
