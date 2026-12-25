import Link from "next/link";
import { logout } from "@/app/actions/auth";
import { getUser } from "@/lib/dal";

export default async function Dashboard() {
  const user = await getUser();                                      // redirects to /login when there is no valid session
  return (
    <section className="rounded-xl border bg-white p-8">
      <h1 className="text-2xl font-semibold">Dashboard</h1>
      <p className="mt-2" data-testid="who">Signed in as {user.name} ({user.role})</p>
      <div className="mt-6 flex gap-3">
        <Link href="/admin" className="rounded-md border px-4 py-2">Admin settings</Link>
        <form action={logout}><button className="rounded-md bg-slate-800 px-4 py-2 text-white">Sign out</button></form>
      </div>
    </section>
  );
}
