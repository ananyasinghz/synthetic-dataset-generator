import * as React from "react";
import { cn } from "../../lib/utils";

export function Progress({
  value,
  className,
}: {
  value: number,
  className?: string,
}) {
  return (
    <div className={cn("w-full h-3 rounded-full bg-gray-200", className)}>
      <div
        className="h-3 rounded-full bg-blue-600 transition-all"
        style={{ width: `${value}%` }}
      />
    </div>
  );
}
