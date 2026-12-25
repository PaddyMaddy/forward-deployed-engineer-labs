"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState, useTransition } from "react";

// Filters live in the URL (?q=&priority=), so a filtered view can be bookmarked and shared.
export function Filters() {
  const router = useRouter();
  const pathname = usePathname();
  const params = useSearchParams();
  const [q, setQ] = useState(params.get("q") ?? "");
  const [pending, startTransition] = useTransition();

  function update(key: string, value: string) {
    const next = new URLSearchParams(params);
    if (value) next.set(key, value); else next.delete(key);
    startTransition(() => router.replace(`${pathname}?${next}` as never));
  }

  useEffect(() => {                                       // debounce typing: one request 300 ms after the last key
    const id = setTimeout(() => { if (q !== (params.get("q") ?? "")) update("q", q); }, 300);
    return () => clearTimeout(id);
  });

  return (
    <div className="mb-4 flex flex-wrap items-end gap-3">
      <label className="text-sm">Search
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Title or INC number"
               className="mt-1 block w-64 rounded-md border px-2 py-1.5" />
      </label>
      <label className="text-sm">Priority
        <select defaultValue={params.get("priority") ?? ""} onChange={(e) => update("priority", e.target.value)}
                className="mt-1 block rounded-md border px-2 py-1.5">
          <option value="">All</option><option value="1">P1</option><option value="2">P2</option><option value="3">P3</option><option value="4">P4</option>
        </select>
      </label>
      {pending && <span className="text-sm text-slate-500" role="status">Loading...</span>}
    </div>
  );
}
