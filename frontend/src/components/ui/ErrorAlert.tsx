import React from "react";
import { AlertCircle, X } from "lucide-react";
import { formatApiError } from "@/lib/error-formatter";
import clsx from "clsx";

export interface ErrorAlertProps {
  error: any;
  title?: string;
  onDismiss?: () => void;
  className?: string;
}

export const ErrorAlert: React.FC<ErrorAlertProps> = ({
  error,
  title = "Something went wrong",
  onDismiss,
  className
}) => {
  if (!error) return null;

  const errorMessage = formatApiError(error);

  return (
    <div
      className={clsx(
        "p-4 rounded-xl bg-rose-50/90 border border-rose-200 text-rose-900 flex items-start gap-3 shadow-xs animate-in fade-in duration-200",
        className
      )}
      role="alert"
    >
      <AlertCircle className="w-5 h-5 text-rose-600 flex-shrink-0 mt-0.5" />
      <div className="flex-1 min-w-0">
        {title && <h4 className="text-xs font-bold text-rose-950">{title}</h4>}
        <p className="text-xs text-rose-800 mt-0.5 leading-relaxed break-words">{errorMessage}</p>
      </div>
      {onDismiss && (
        <button
          type="button"
          onClick={onDismiss}
          className="text-rose-400 hover:text-rose-700 p-1 rounded-lg hover:bg-rose-100 transition-colors"
          title="Dismiss alert"
        >
          <X className="w-4 h-4" />
        </button>
      )}
    </div>
  );
};
