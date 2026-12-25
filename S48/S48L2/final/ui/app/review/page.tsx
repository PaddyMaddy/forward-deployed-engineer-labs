import { ReviewScreen } from "@/components/ReviewScreen";

// /review?id=2  (a query parameter instead of a [id] folder keeps every file name plain ASCII for the exercise files)
export default async function ReviewPage({ searchParams }: { searchParams: Promise<{ id?: string }> }) {
  const { id } = await searchParams;
  if (!id) return <p>Pick an invoice from the queue.</p>;
  return <ReviewScreen id={Number(id)} />;
}
