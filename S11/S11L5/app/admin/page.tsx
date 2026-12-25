import Link from "next/link";
import { getUser } from "@/lib/dal";

export default async function AdminPage() {
  const user = await getUser();
  if (user.role !== "admin") {                                       // authorization: signed in is not the same as allowed
    return (
      <section role="alert" className="rounded-xl border border-amber-200 bg-amber-50 p-8">
        <h1 className="text-xl font-semibold">403: Admins only</h1>
        <p className="mt-2 text-sm">{user.name}, your role ({user.role}) cannot change console settings.</p>
        <Link href="/dashboard" className="mt-4 inline-block underline">Back to the dashboard</Link>
      </section>
    );
  }
  return (
    <section className="rounded-xl border bg-white p-8">
      <h1 className="text-2xl font-semibold">Admin settings</h1>
      <p className="mt-2 text-slate-600">Only admins see this page. Signed in as {user.name}.</p>
    </section>
  );
}
