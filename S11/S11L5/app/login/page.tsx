import { LoginForm } from "./LoginForm";

export default async function LoginPage({ searchParams }: { searchParams: Promise<{ next?: string }> }) {
  const { next } = await searchParams;
  return (
    <section className="mx-auto max-w-sm rounded-xl border bg-white p-8">
      <h1 className="text-xl font-semibold">Sign in</h1>
      <p className="mb-6 mt-1 text-sm text-slate-500">PaddyMaddy Console</p>
      <LoginForm next={next ?? ""} />
    </section>
  );
}
